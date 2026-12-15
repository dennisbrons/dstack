"""Detect GitHub PR activity that needs a prepared proposal.

Kinds: my-pr (PRs I opened), review-request (PRs that request my review),
reviewed (open PRs where my latest review is not an approval) and mention
(PRs where someone named me).

poll [--scheduled | --hourly] [--peek]
                    Print {"items", "gone", "digest"} as JSON. With --scheduled,
                    print {"skipped": ...} unless the daily run is due. With
                    --hourly, print {"skipped": ...} outside working hours or
                    when the last hourly run is more recent than the interval. With
                    --peek, print only the digest and leave PR state untouched.
ack                 Record an item as handled once its T3 thread has it.
link                Record a PR's T3 thread without marking its activity handled.
forget              Drop a gone PR from state; the dispatcher then settles its thread.
mode show | set | clear
                    Show, replace or clear the mode that limits which items poll
                    routes. poll moves the items the mode leaves out to "held",
                    unacked, so they come back once the mode ends.
reset-rounds        Clear a PR's reconcile count after I chose to continue.
seed                Mark everything currently visible as handled.
"""

from __future__ import annotations

import argparse
import functools
import json
import re
import statistics
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any, Literal, TypedDict, cast

# State and config stay outside the dstack repo so a reinstall or a branch switch
# never loses which PR activity was already handled.
DATA_DIR = Path.home() / ".claude" / "pr-watch"
STATE_FILE = DATA_DIR / "state.json"
CONFIG_FILE = DATA_DIR / "config.json"
MODE_FILE = DATA_DIR / "mode.json"
PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
# Rendered prompts live in files so the dispatcher can launch a thread with a short
# pointer instead of pasting several kilobytes into each call.
OUTBOX_DIR = DATA_DIR / "outbox"

# Parsed GitHub JSON. The GraphQL query and the REST docs fix its shape, and a
# TypedDict per node would only restate the query.
JsonObject = dict[str, Any]

MENTION_REASONS = {"mention", "team_mention"}
FAILING_ROLLUP = {"FAILURE", "ERROR"}
FAILING_CHECK = {"FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "STARTUP_FAILURE", "ACTION_REQUIRED"}
FIRST_NOTIFICATION_LOOKBACK = timedelta(days=14)
INTERVAL_TOLERANCE = timedelta(minutes=5)
MIN_REVIEWS_FOR_RANKING = 2
# Re-read a day of notifications each poll so a dispatch that failed before
# `ack` is retried; per-PR markers drop what was already handled.
NOTIFICATION_OVERLAP = timedelta(days=1)

PR_FIELDS = """
  number url title isDraft createdAt headRefName baseRefName headRefOid
  repository { nameWithOwner }
  author { login }
"""

# A review's inline comments arrive through reviewThreads, so an empty-bodied
# COMMENTED review is not activity on its own.
FEEDBACK_FIELDS = """
  reviews(last: 50) { nodes { author { __typename login } state body submittedAt url commit { oid } } }
  comments(last: 50) { nodes { author { __typename login } createdAt } }
  reviewThreads(last: 100) { nodes { isResolved comments(last: 20) { nodes { author { __typename login } createdAt } } } }
"""

# The reviewed search runs on every poll, so a review I submitted from another
# session or by hand is picked up without any local record of it.
QUERY_TEMPLATE = """
query {
  viewer { login }
  mine: search(query: "is:pr is:open author:@me archived:false", type: ISSUE, first: 50) {
    nodes { ... on PullRequest {
      PR_FIELDS
      reviewDecision
      reviewRequests(first: 30) { nodes { requestedReviewer { __typename ... on User { login } ... on Team { combinedSlug } } } }
      commits(last: 1) { nodes { commit { committedDate statusCheckRollup {
        state
        contexts(first: 50) { nodes {
          __typename
          ... on CheckRun { name conclusion }
          ... on StatusContext { context state }
        } }
      } } } }
      FEEDBACK_FIELDS
    } }
  }
  reviewed: search(query: "is:pr is:open reviewed-by:@me -author:@me archived:false", type: ISSUE, first: 50) {
    nodes { ... on PullRequest {
      PR_FIELDS
      FEEDBACK_FIELDS
    } }
  }
  asked: search(query: "is:pr is:open REVIEW_FILTER:@me archived:false", type: ISSUE, first: 50) {
    nodes { ... on PullRequest {
      PR_FIELDS
      timelineItems(itemTypes: [REVIEW_REQUESTED_EVENT], last: 20) { nodes { ... on ReviewRequestedEvent {
        createdAt
        requestedReviewer { __typename ... on User { login } ... on Team { slug } }
      } } }
    } }
  }
}
"""

HISTORY_QUERY = """
query($q: String!, $n: Int!) {
  search(query: $q, type: ISSUE, first: $n) {
    nodes { ... on PullRequest {
      createdAt
      author { login }
      reviews(first: 30) { nodes { author { login } submittedAt } }
      timelineItems(itemTypes: [REVIEW_REQUESTED_EVENT], first: 20) { nodes { ... on ReviewRequestedEvent {
        createdAt
        requestedReviewer { __typename ... on Team { combinedSlug } }
      } } }
    } }
  }
}
"""

Kind = Literal["my-pr", "review-request", "reviewed", "mention"]
# Follow-ups and mentions ask for my input on someone else's PR, so they sort with reviews.
KIND_EMOJI: dict[Kind, str] = {"my-pr": "✏️", "review-request": "🔍",
                               "reviewed": "🔍", "mention": "🔍"}
# A new thread starts working at once; it sets its own state emoji from then on.
WORKING_EMOJI = "🛠️"
ReviewScope = Literal["all", "existing", "off"]
MyPrScope = Literal["all", "comments", "off"]
REVIEW_KINDS: frozenset[Kind] = frozenset({"review-request", "reviewed"})
# Reviews cost the most and run with the most autonomy, so a run only lists them until a mode turns them on.
DEFAULT_REVIEW_SCOPE: ReviewScope = "off"
MY_PR_COMMENT_REASON = "feedback"
# Held items keep this reason. The dispatcher still routes one when its lookup finds the PR's review thread.
NO_REVIEW_THREAD = "no review thread"
# An approval ends my part in a PR. Any other latest review leaves me waiting on the author.
FINISHED_REVIEW = "APPROVED"


class Author(TypedDict):
    __typename: str
    login: str


class Config(TypedDict):
    include_bots: list[str]
    ignore_users: list[str]
    skip_drafts_for_review: bool
    include_team_requests: bool
    include_mentions: bool
    max_reconcile_rounds: int
    daily_time: str
    workdays: list[int]
    work_from: str
    work_until: str
    interval_minutes: int
    reviewer_nudge_after_hours: int
    reviewer_nudge_every_days: int
    reviewer_history_prs: int
    reviewer_candidates: int


class Mode(TypedDict, total=False):
    """Limits on what poll routes. A missing field means its default: reviews off, everything else on."""
    reviews: ReviewScope
    my_prs: MyPrScope
    mentions: bool
    # PR URLs or T3 thread ids. When set, every other item is held.
    only: list[str]
    # The first day the mode no longer applies, as YYYY-MM-DD.
    until: str
    note: str


class PrEntry(TypedDict, total=False):
    marker: str
    url: str
    thread_id: str
    thread_link: str
    rounds: int


class State(TypedDict):
    prs: dict[str, PrEntry]
    last_daily_run: str
    last_interval_run: str
    notifications_since: str


DEFAULT_CONFIG: Config = {
    "include_bots": [],
    "ignore_users": [],
    "skip_drafts_for_review": True,
    "include_team_requests": False,
    "include_mentions": True,
    "max_reconcile_rounds": 3,
    "daily_time": "08:00",
    "workdays": [0, 1, 2, 3, 4],
    "work_from": "08:00",
    "work_until": "19:00",
    "interval_minutes": 60,
    "reviewer_nudge_after_hours": 4,
    "reviewer_nudge_every_days": 2,
    "reviewer_history_prs": 50,
    "reviewer_candidates": 3,
}


@dataclass
class Pr:
    """The fields every kind needs, whichever API it came from."""
    repo: str
    number: int
    url: str
    title: str
    author: str
    head_ref: str
    base_ref: str
    head_sha: str


@dataclass
class Item:
    key: str
    kind: Kind
    repo: str
    number: int
    url: str
    title: str
    head_ref: str
    base_ref: str
    marker: str
    previous_marker: str | None
    reasons: list[str]
    rounds: int
    thread_id: str | None
    thread_link: str | None
    thread_title: str
    prompt_file: str
    reconcile_file: str


@dataclass
class Held:
    item: Item
    reason: str

    def as_json(self) -> JsonObject:
        return {**asdict(self.item), "held": self.reason}


@dataclass
class Gone:
    key: str
    url: str
    thread_id: str
    thread_link: str | None


@dataclass
class DigestRow:
    url: str
    kind: Kind
    title: str
    waiting_since: str
    waited_days: float
    status: str
    thread_link: str | None = None
    jira: list[str] = field(default_factory=list)
    needs_action: bool = True


@dataclass
class Collected:
    items: list[Item] = field(default_factory=list)
    live: set[str] = field(default_factory=set)
    digest: list[DigestRow] = field(default_factory=list)


def utcnow() -> datetime:
    return datetime.now(UTC)


def iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(text: str) -> datetime:
    return datetime.fromisoformat(text)


def load_json(path: Path, default: JsonObject) -> JsonObject:
    try:
        return cast(JsonObject, json.loads(path.read_text(encoding="utf-8")))
    except FileNotFoundError:
        return default


def stripped_prs(prs: dict[str, PrEntry]) -> dict[str, PrEntry]:
    """Values passed through a Windows bash loop can carry a trailing carriage return."""
    return {key.strip(): cast(PrEntry, {field: value.strip() if isinstance(value, str) else value
                                        for field, value in entry.items()})
            for key, entry in prs.items()}


def load_state() -> State:
    raw = load_json(STATE_FILE, {})
    return {
        "prs": stripped_prs(raw.get("prs", {})),
        "last_daily_run": raw.get("last_daily_run", ""),
        "last_interval_run": raw.get("last_interval_run", ""),
        "notifications_since": raw.get("notifications_since", ""),
    }


def save_state(state: State) -> None:
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True), encoding="utf-8")
    tmp.replace(STATE_FILE)


def gh_json(args: list[str]) -> object:
    out = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return json.loads(out) if out.strip() else None


def fetch(config: Config) -> JsonObject:
    review_filter = "review-requested" if config["include_team_requests"] else "user-review-requested"
    query = (QUERY_TEMPLATE.replace("PR_FIELDS", PR_FIELDS).replace("FEEDBACK_FIELDS", FEEDBACK_FIELDS)
             .replace("REVIEW_FILTER", review_filter))
    data = gh_json(["api", "graphql", "-f", f"query={query}"])
    assert isinstance(data, dict)
    return cast(JsonObject, data["data"])


def daily_run_due(state: State, config: Config, now: datetime) -> str | None:
    """Return why the scheduled run should be skipped, or None when it is due."""
    if now.weekday() not in config["workdays"]:
        return "not a workday"
    if now.strftime("%H:%M") < config["daily_time"]:
        return f"before {config['daily_time']}"
    if state["last_daily_run"] == now.date().isoformat():
        return "already ran today"
    return None


def interval_run_due(state: State, config: Config, now: datetime) -> str | None:
    """Return why an hourly run should be skipped, or None when it is due."""
    if now.weekday() not in config["workdays"]:
        return "not a workday"
    clock = now.strftime("%H:%M")
    if not config["work_from"] <= clock < config["work_until"]:
        return f"outside {config['work_from']} to {config['work_until']}"
    if state["last_interval_run"]:
        elapsed = now - datetime.fromisoformat(state["last_interval_run"])
        # A run fired a little early by the scheduler should still count as due.
        if elapsed < timedelta(minutes=config["interval_minutes"]) - INTERVAL_TOLERANCE:
            return f"last run {int(elapsed.total_seconds() // 60)} minutes ago"
    return None


PARTIAL = re.compile(r"\{\{>\s*([\w-]+)\s*\}\}")
PARTIAL_DEPTH = 3


def fill(template_name: str, values: dict[str, str]) -> str:
    text = (PROMPTS_DIR / f"{template_name}.md").read_text(encoding="utf-8")
    # Partials may include partials; the depth cap stops a partial that includes itself.
    for _ in range(PARTIAL_DEPTH):
        text, count = PARTIAL.subn(
            lambda m: (PROMPTS_DIR / "partials" / f"{m.group(1)}.md").read_text(encoding="utf-8").rstrip("\n"),
            text,
        )
        if not count:
            break
    for name, value in values.items():
        text = text.replace("{{" + name + "}}", value)
    return text


def is_counted(author: Author | None, me: str, config: Config) -> bool:
    if author is None:
        return False
    login = author["login"]
    if login == me or login in config["ignore_users"]:
        return False
    return author["__typename"] != "Bot" or login in config["include_bots"]


def is_mine(author: Author | None, me: str) -> bool:
    return author is not None and author["login"] == me


def pr_from_graphql(node: JsonObject) -> Pr:
    return Pr(
        repo=node["repository"]["nameWithOwner"],
        number=node["number"],
        url=node["url"],
        title=node["title"],
        author=(node["author"] or {}).get("login", "unknown"),
        head_ref=node["headRefName"],
        base_ref=node["baseRefName"],
        head_sha=node["headRefOid"],
    )


def pr_from_rest(pull: JsonObject) -> Pr:
    return Pr(
        repo=pull["base"]["repo"]["full_name"],
        number=pull["number"],
        url=pull["html_url"],
        title=pull["title"],
        author=pull["user"]["login"],
        head_ref=pull["head"]["ref"],
        base_ref=pull["base"]["ref"],
        head_sha=pull["head"]["sha"],
    )


JIRA_KEY = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")


def jira_keys(pr: Pr) -> list[str]:
    return sorted(set(JIRA_KEY.findall(f"{pr.title} {pr.head_ref.upper()}")))


CONVENTIONAL_PREFIX = re.compile(r"^[a-z]+(\([^)]*\))?!?:\s*")


def title_topic(title: str) -> str:
    """The PR title without Jira keys, empty brackets or a conventional-commit prefix."""
    topic = re.sub(r"[\[(]\s*[\])]", "", JIRA_KEY.sub("", title))
    return CONVENTIONAL_PREFIX.sub("", topic.strip(" :-|/")).strip(" :-|/") or title


def title_tail(pr: Pr) -> str:
    """The Jira keys and PR number that end every PR thread title."""
    return " ".join([*jira_keys(pr), f"{pr.repo.split('/')[-1]}#{pr.number}"])


def thread_title(kind: Kind, pr: Pr) -> str:
    return f"{WORKING_EMOJI} {KIND_EMOJI[kind]} {title_topic(pr.title)} {title_tail(pr)}"


def pr_key(kind: Kind, pr: Pr) -> str:
    return f"{kind}:{pr.repo}#{pr.number}"


def waited_days(since: str, now: datetime) -> float:
    return round((now - parse_iso(since)).total_seconds() / 86400, 1)


def write_outbox(key: str, part: str, text: str) -> str:
    OUTBOX_DIR.mkdir(exist_ok=True)
    path = OUTBOX_DIR / f"{re.sub(r'[^A-Za-z0-9.-]+', '_', key)}.{part}.md"
    path.write_text(text, encoding="utf-8")
    return path.as_posix()


def reconcile_template(rounds: int, config: Config) -> str:
    return "cap" if rounds >= config["max_reconcile_rounds"] else "reconcile"


def make_item(kind: Kind, pr: Pr, marker: str, reasons: list[str], entry: PrEntry,
              config: Config, extra: dict[str, str]) -> Item:
    previous = entry.get("marker")
    rounds = entry.get("rounds", 0)
    key = pr_key(kind, pr)
    values = {
        "key": key,
        "repo": pr.repo,
        "number": str(pr.number),
        "url": pr.url,
        "title": pr.title,
        "author": pr.author,
        "head_ref": pr.head_ref,
        "base_ref": pr.base_ref,
        "head_sha": pr.head_sha,
        "marker": marker,
        "previous_marker": previous or "none",
        "reasons": ", ".join(reasons),
        "rounds": str(rounds),
        "nudge_block": "",
        "kind_emoji": KIND_EMOJI[kind],
        "title_tail": title_tail(pr),
        **extra,
    }
    return Item(
        key=key,
        kind=kind,
        repo=pr.repo,
        number=pr.number,
        url=pr.url,
        title=pr.title,
        head_ref=pr.head_ref,
        base_ref=pr.base_ref,
        marker=marker,
        previous_marker=previous,
        reasons=reasons,
        rounds=rounds,
        thread_id=entry.get("thread_id"),
        thread_link=entry.get("thread_link"),
        thread_title=thread_title(kind, pr),
        prompt_file=write_outbox(key, "prompt", fill(kind, values)),
        reconcile_file=write_outbox(key, "reconcile", fill(reconcile_template(rounds, config), values)),
    )


# --- my PRs -----------------------------------------------------------------

def feedback_stamps(node: JsonObject, me: str, config: Config) -> tuple[list[str], list[str]]:
    """Return (stamps of counted feedback from others, stamps of my own replies)."""
    theirs: list[str] = []
    mine: list[str] = []
    for review in node["reviews"]["nodes"]:
        if not review["submittedAt"]:
            continue
        if is_mine(review["author"], me):
            mine.append(review["submittedAt"])
        elif is_counted(review["author"], me, config) and (review["body"].strip() or review["state"] == "CHANGES_REQUESTED"):
            theirs.append(review["submittedAt"])
    comments = node["comments"]["nodes"] + [c for t in node["reviewThreads"]["nodes"] for c in t["comments"]["nodes"]]
    for comment in comments:
        if is_mine(comment["author"], me):
            mine.append(comment["createdAt"])
        elif is_counted(comment["author"], me, config):
            theirs.append(comment["createdAt"])
    return theirs, mine


def unanswered_bot_threads(node: JsonObject, me: str, config: Config) -> list[str]:
    """Return the start stamps of unresolved threads a bot opened that I never replied to.

    Bots do not count as feedback, so without this a bot's open point on my PR stays
    invisible until it merges past it.
    """
    stamps: list[str] = []
    for thread in node["reviewThreads"]["nodes"]:
        comments = thread["comments"]["nodes"]
        if thread["isResolved"] or not comments:
            continue
        opener = comments[0]["author"]
        if opener is None or opener["__typename"] != "Bot" or is_counted(opener, me, config):
            continue
        if any(is_mine(c["author"], me) for c in comments[1:]):
            continue
        stamps.append(comments[0]["createdAt"])
    return sorted(stamps)


def failing_checks(node: JsonObject) -> tuple[list[str], str]:
    """Return (names of failing checks on the head commit, commit date)."""
    commits = node["commits"]["nodes"]
    if not commits:
        return [], ""
    commit = commits[0]["commit"]
    rollup = commit["statusCheckRollup"]
    if not rollup or rollup["state"] not in FAILING_ROLLUP:
        return [], commit["committedDate"]
    names = [
        ctx.get("name") or ctx.get("context", "?")
        for ctx in rollup["contexts"]["nodes"]
        if (ctx.get("conclusion") or ctx.get("state")) in FAILING_CHECK
    ]
    return names or ["(unnamed check)"], commit["committedDate"]


def split_marker(marker: str | None) -> tuple[str, str, str]:
    """A my-pr marker is "<latest feedback stamp>|<head sha with failing CI>|<date of last reviewer nudge>".

    Each part may be empty.
    """
    parts = (marker or "").split("|")
    parts += [""] * (3 - len(parts))
    return parts[0], parts[1], parts[2]


@dataclass
class Candidate:
    login: str
    reviews: int
    median_hours: float | None
    last_review: str | None
    maintainer: bool

    def describe(self) -> str:
        if self.median_hours is None:
            return f"{self.login}: team maintainer, no reviews in the recent history of this repo"
        role = ", team maintainer" if self.maintainer else ""
        return (f"{self.login}: {self.reviews} review(s) in recent merged PRs, median first response "
                f"{self.median_hours:.1f} h, last review {(self.last_review or '')[:10]}{role}")


@functools.cache
def team_members(combined_slug: str, role: str = "all") -> frozenset[str]:
    org, slug = combined_slug.split("/", 1)
    logins = gh_json(["api", "--paginate", "--slurp", f"orgs/{org}/teams/{slug}/members?role={role}&per_page=100"])
    assert isinstance(logins, list)
    return frozenset(member["login"] for page in logins for member in page)


@functools.cache
def review_history(repo: str, count: int) -> tuple[JsonObject, ...]:
    query = f"repo:{repo} is:pr is:merged sort:updated-desc"
    data = gh_json(["api", "graphql", "-f", f"query={HISTORY_QUERY}", "-f", f"q={query}", "-F", f"n={count}"])
    assert isinstance(data, dict)
    return tuple(data["data"]["search"]["nodes"])


def rank_candidates(repo: str, team: str, me: str, config: Config) -> list[Candidate]:
    """Team members who reviewed recent merged PRs in this repo, fastest first response first.

    The response clock starts when the team was requested, or when the PR opened if the
    request predates the timeline.
    """
    members = team_members(team) - {me}
    maintainers = team_members(team, "maintainer")
    hours: dict[str, list[float]] = {}
    last: dict[str, str] = {}
    for pr in review_history(repo, config["reviewer_history_prs"]):
        team_requests = [
            e["createdAt"] for e in pr["timelineItems"]["nodes"]
            if (e.get("requestedReviewer") or {}).get("combinedSlug") == team
        ]
        start = parse_iso(min(team_requests, default=pr["createdAt"]))
        first_review: dict[str, str] = {}
        for review in pr["reviews"]["nodes"]:
            login = (review["author"] or {}).get("login")
            if login in members and review["submittedAt"]:
                first_review[login] = min(first_review.get(login, review["submittedAt"]), review["submittedAt"])
        for login, stamp in first_review.items():
            hours.setdefault(login, []).append(max(0.0, (parse_iso(stamp) - start).total_seconds() / 3600))
            last[login] = max(last.get(login, ""), stamp)

    ranked = [
        Candidate(login, len(h), statistics.median(h), last[login], login in maintainers)
        for login, h in hours.items()
    ]
    # One quick review is luck; rank people with a track record first.
    ranked.sort(key=lambda c: (c.reviews < MIN_REVIEWS_FOR_RANKING, c.median_hours or 0.0, -c.reviews))
    ranked += [Candidate(login, 0, None, None, True) for login in sorted(maintainers - set(hours) - {me})]
    return ranked[: config["reviewer_candidates"]]


def teams_without_review(node: JsonObject, me: str) -> list[str]:
    """Requested teams whose members have not reviewed this PR yet, while it still needs approval."""
    if node["isDraft"] or node["reviewDecision"] != "REVIEW_REQUIRED":
        return []
    reviewers = {(r["author"] or {}).get("login") for r in node["reviews"]["nodes"]} - {me}
    teams = [
        r["requestedReviewer"]["combinedSlug"] for r in node["reviewRequests"]["nodes"]
        if (r["requestedReviewer"] or {}).get("__typename") == "Team"
    ]
    return [t for t in teams if not reviewers & team_members(t)]


def nudge_due(node: JsonObject, last_nudge: str, config: Config, now: datetime) -> bool:
    if (now - parse_iso(node["createdAt"])).total_seconds() < config["reviewer_nudge_after_hours"] * 3600:
        return False
    if not last_nudge:
        return True
    return (now.date() - datetime.fromisoformat(last_nudge).date()).days >= config["reviewer_nudge_every_days"]


def nudge_block(pr: Pr, teams: list[str], me: str, config: Config) -> str:
    lines = []
    for team in teams:
        candidates = rank_candidates(pr.repo, team, me, config)
        listed = "\n".join(f"  {i}. {c.describe()}" for i, c in enumerate(candidates, 1)) or "  (no candidates found)"
        lines.append(f"- {team} ({len(team_members(team))} members):\n{listed}")
    return fill("nudge", {"teams": ", ".join(teams), "candidates": "\n".join(lines), "url": pr.url})


def collect_my_prs(data: JsonObject, state: State, config: Config, now: datetime, out: Collected) -> None:
    me = data["viewer"]["login"]
    for node in data["mine"]["nodes"]:
        pr = pr_from_graphql(node)
        key = pr_key("my-pr", pr)
        out.live.add(key)
        entry = state["prs"].get(key, {})
        theirs, mine = feedback_stamps(node, me, config)
        failing, committed = failing_checks(node)
        seen_feedback, seen_ci, last_nudge = split_marker(entry.get("marker"))
        idle_teams = teams_without_review(node, me)
        nudging = bool(idle_teams) and nudge_due(node, last_nudge, config, now)

        reasons: list[str] = []
        if any(s > seen_feedback for s in theirs):
            reasons.append("feedback")
        if failing and seen_ci != pr.head_sha:
            reasons.append("ci-failure")
        if nudging:
            reasons.append("needs-reviewer")
        if reasons:
            nudge_date = now.date().isoformat() if nudging else last_nudge
            marker = f"{max(theirs, default=seen_feedback)}|{pr.head_sha if failing else ''}|{nudge_date}"
            extra = {
                "failing_checks": ", ".join(failing) or "none",
                "nudge_block": nudge_block(pr, idle_teams, me, config) if nudging else "",
            }
            out.items.append(make_item("my-pr", pr, marker, reasons, entry, config, extra))

        my_last = max([*mine, committed], default="")
        waiting = sorted(s for s in theirs if s > my_last)
        status = []
        if waiting:
            status.append(f"{len(waiting)} unanswered comment(s)")
        if failing:
            status.append(f"CI failing: {', '.join(failing)}")
        if node["reviewDecision"]:
            status.append(node["reviewDecision"].lower().replace("_", " "))
        if idle_teams:
            status.append(f"no review yet from {', '.join(idle_teams)}")
        bot_waiting = unanswered_bot_threads(node, me, config)
        if bot_waiting:
            status.append(f"{len(bot_waiting)} bot thread(s) with no reply")
        since = waiting[0] if waiting else (committed if failing else bot_waiting[0] if bot_waiting
                                            else node["createdAt"] if idle_teams else "")
        out.digest.append(DigestRow(pr.url, "my-pr", pr.title, since or node["createdAt"],
                                    waited_days(since or node["createdAt"], now),
                                    "; ".join(status) or "open", entry.get("thread_link"),
                                    jira_keys(pr), needs_action=bool(since)))


# --- review requests --------------------------------------------------------

def requested_since(node: JsonObject, me: str) -> str:
    events = node["timelineItems"]["nodes"]
    created: str = node["createdAt"]
    for_me: list[str] = [e["createdAt"] for e in events if (e.get("requestedReviewer") or {}).get("login") == me]
    any_request: list[str] = [e["createdAt"] for e in events]
    return max(for_me, default=max(any_request, default=created))


def collect_review_requests(data: JsonObject, state: State, config: Config, now: datetime, out: Collected) -> None:
    me = data["viewer"]["login"]
    for node in data["asked"]["nodes"]:
        if node["isDraft"] and config["skip_drafts_for_review"]:
            continue
        pr = pr_from_graphql(node)
        key = pr_key("review-request", pr)
        out.live.add(key)
        entry = state["prs"].get(key, {})
        since = requested_since(node, me)
        if entry.get("marker") != pr.head_sha:
            reasons = ["new head" if entry.get("marker") else "review requested"]
            out.items.append(make_item("review-request", pr, pr.head_sha, reasons, entry, config, {}))
        out.digest.append(DigestRow(pr.url, "review-request", pr.title, since, waited_days(since, now),
                                    f"review requested by {pr.author}", entry.get("thread_link"), jira_keys(pr)))


# --- PRs I reviewed ---------------------------------------------------------

def my_latest_review(node: JsonObject, me: str) -> JsonObject | None:
    submitted = [r for r in node["reviews"]["nodes"] if r["submittedAt"] and is_mine(r["author"], me)]
    return max(submitted, key=lambda r: str(r["submittedAt"]), default=None)


def reviewed_marker(head_sha: str, feedback: str) -> str:
    """A reviewed marker is "<head sha>|<newest counted feedback stamp from others>".

    Commit dates come from the committer's clock, so a push is detected by its sha,
    and only GitHub's own comment and review stamps are compared as times.
    """
    return f"{head_sha}|{feedback}"


def review_label(review: JsonObject) -> str:
    return str(review["state"]).lower().replace("_", " ")


def routed_feedback(marker: str | None) -> str:
    return (marker or "").partition("|")[2]


def collect_reviewed(data: JsonObject, state: State, config: Config, now: datetime, out: Collected) -> None:
    """Follow up on my reviews: route a PR only for activity by others after my latest review.

    A PR that still requests my review is followed up on feedback only. Its pushes
    belong to the review-request kind, which already routes on every new head.
    """
    me = data["viewer"]["login"]
    asked = {pr_key("review-request", pr_from_graphql(n)) for n in data["asked"]["nodes"]}
    routing = {item.key for item in out.items}
    for node in data["reviewed"]["nodes"]:
        if node["isDraft"] and config["skip_drafts_for_review"]:
            continue
        pr = pr_from_graphql(node)
        if pr.author == me:
            continue
        request_key = pr_key("review-request", pr)
        still_asked = request_key in asked
        review = my_latest_review(node, me)
        if review is None or review["state"] == FINISHED_REVIEW:
            continue
        key = pr_key("reviewed", pr)
        out.live.add(key)
        entry = state["prs"].get(key, {})
        if not entry.get("thread_id"):
            # The review itself usually ran in the review-request thread, which holds its history.
            requested = state["prs"].get(request_key, {})
            entry = {**entry}
            if "thread_id" in requested:
                entry["thread_id"] = requested["thread_id"]
            if "thread_link" in requested:
                entry["thread_link"] = requested["thread_link"]
        reviewed_at: str = review["submittedAt"]
        reviewed_head = (review.get("commit") or {}).get("oid", "")
        feedback = max(feedback_stamps(node, me, config)[0], default="")
        pushed = reviewed_head != pr.head_sha and not still_asked
        reasons = ["push since my review"] if pushed else []
        if feedback > reviewed_at:
            reasons.append("feedback since my review")
        waiting_on_me = bool(reasons)
        marker = reviewed_marker(pr.head_sha, feedback)
        is_new = (feedback != routed_feedback(entry.get("marker")) if still_asked
                  else marker != entry.get("marker"))
        if waiting_on_me and is_new and request_key not in routing:
            extra = {"review_state": review_label(review), "review_at": reviewed_at,
                     "review_url": review.get("url") or pr.url, "review_head": reviewed_head or "unknown"}
            out.items.append(make_item("reviewed", pr, marker, reasons, entry, config, extra))
        status = (f"new activity since my {review_label(review)} review" if waiting_on_me
                  else f"waiting on {pr.author} since my {review_label(review)} review")
        if still_asked:
            for row in out.digest:
                if row.url == pr.url and row.kind == "review-request" and waiting_on_me:
                    row.status = f"{row.status}; {status}"
            continue
        since = max(feedback, reviewed_at)
        out.digest.append(DigestRow(pr.url, "reviewed", pr.title, since, waited_days(since, now), status,
                                    entry.get("thread_link"), jira_keys(pr), needs_action=waiting_on_me))


# --- mentions ---------------------------------------------------------------

def latest_mention(pr: Pr, me: str) -> str | None:
    """Newest comment or review that names @me, or None (a team mention names the team)."""
    pattern = re.compile(rf"@{re.escape(me)}\b", re.IGNORECASE)
    stamps: list[str] = []
    sources = [
        (f"repos/{pr.repo}/issues/{pr.number}/comments", "created_at"),
        (f"repos/{pr.repo}/pulls/{pr.number}/comments", "created_at"),
        (f"repos/{pr.repo}/pulls/{pr.number}/reviews", "submitted_at"),
    ]
    for path, stamp_field in sources:
        rows = gh_json(["api", "--paginate", "--slurp", path])
        assert isinstance(rows, list)
        for row in (r for page in rows for r in page):
            if row.get("body") and pattern.search(row["body"]) and row.get(stamp_field):
                stamps.append(row[stamp_field])
    return max(stamps, default=None)


def mentioned_prs(state: State, now: datetime) -> dict[str, tuple[str, str]]:
    """Map PR API url to (notification updated_at, reason) for mentions since the last poll."""
    since = state["notifications_since"]
    start = parse_iso(since) - NOTIFICATION_OVERLAP if since else now - FIRST_NOTIFICATION_LOOKBACK
    pages = gh_json(["api", "--paginate", "--slurp", f"notifications?all=true&since={iso(start)}&per_page=100"])
    assert isinstance(pages, list)
    found: dict[str, tuple[str, str]] = {}
    for note in (n for page in pages for n in page):
        if note["reason"] in MENTION_REASONS and note["subject"]["type"] == "PullRequest" and note["subject"]["url"]:
            url = note["subject"]["url"]
            if url not in found or note["updated_at"] > found[url][0]:
                found[url] = (note["updated_at"], note["reason"])
    return found


def collect_mentions(data: JsonObject, state: State, config: Config, now: datetime, out: Collected) -> None:
    if not config["include_mentions"]:
        return
    me = data["viewer"]["login"]
    covered = {pr_key("mention", pr_from_graphql(n)) for n in data["mine"]["nodes"] + data["asked"]["nodes"]}
    # A mention on a PR another kind watches already reaches that PR's thread through that kind.
    covered |= {i.key.replace("reviewed:", "mention:", 1) for i in out.items if i.kind == "reviewed"}
    tracked = {
        key: f"https://api.github.com/repos/{key.split(':', 1)[1].replace('#', '/pulls/')}"
        for key in state["prs"] if key.startswith("mention:")
    }
    notes = mentioned_prs(state, now)
    for api_url in set(notes) | set(tracked.values()):
        pull = gh_json(["api", api_url])
        assert isinstance(pull, dict)
        if pull["state"] != "open":
            continue
        pr = pr_from_rest(pull)
        key = pr_key("mention", pr)
        if key in covered:
            continue
        out.live.add(key)
        entry = state["prs"].get(key, {})
        note_stamp, reason = notes.get(api_url, ("", "mention"))
        marker = latest_mention(pr, me) or note_stamp
        if marker and marker > entry.get("marker", ""):
            reasons = ["team mention" if reason == "team_mention" else "mention"]
            out.items.append(make_item("mention", pr, marker, reasons, entry, config, {"mention_stamp": marker}))
        if marker:
            out.digest.append(DigestRow(pr.url, "mention", pr.title, marker, waited_days(marker, now),
                                        f"{reason.replace('_', ' ')} by others on {pr.author}'s PR",
                                        entry.get("thread_link"), jira_keys(pr)))
    state["notifications_since"] = iso(now)


# --- mode -------------------------------------------------------------------

def load_mode(today: date) -> tuple[Mode, bool]:
    """Return the active mode and whether a stored mode just expired, deleting an expired one."""
    mode = cast(Mode, load_json(MODE_FILE, {}))
    until = mode.get("until")
    if until and today >= date.fromisoformat(until):
        MODE_FILE.unlink(missing_ok=True)
        return {}, True
    return mode, False


def held_reason(item: Item, mode: Mode) -> str | None:
    only = mode.get("only")
    if only and item.url not in only and (item.thread_id is None or item.thread_id not in only):
        return "not in the mode's only list"
    if item.kind in REVIEW_KINDS:
        reviews = mode.get("reviews", DEFAULT_REVIEW_SCOPE)
        if reviews == "off":
            return "reviews off"
        if reviews == "existing" and item.thread_id is None:
            return NO_REVIEW_THREAD
        return None
    if item.kind == "my-pr":
        my_prs = mode.get("my_prs", "all")
        if my_prs == "off":
            return "my PRs off"
        if my_prs == "comments" and MY_PR_COMMENT_REASON not in item.reasons:
            return "only comments on my PRs"
        return None
    if not mode.get("mentions", True):
        return "mentions off"
    return None


def apply_mode(items: list[Item], mode: Mode) -> tuple[list[Item], list[Held]]:
    routed: list[Item] = []
    held: list[Held] = []
    for item in items:
        reason = held_reason(item, mode)
        if reason is None:
            routed.append(item)
        else:
            held.append(Held(item, reason))
    return routed, held


def mode_from_args(args: argparse.Namespace) -> Mode:
    mode: Mode = {}
    if args.reviews:
        mode["reviews"] = args.reviews
    if args.my_prs:
        mode["my_prs"] = args.my_prs
    if args.mentions:
        mode["mentions"] = args.mentions == "on"
    if args.only:
        mode["only"] = args.only
    if args.until:
        mode["until"] = date.fromisoformat(args.until).isoformat()
    if args.note:
        mode["note"] = args.note
    return mode


# --- state upkeep -----------------------------------------------------------

def split_gone(state: State, live: set[str]) -> list[Gone]:
    """Drop closed PRs and answered review requests, so a re-request triggers again.

    Entries with a thread stay until `forget`, so the dispatcher can settle that thread first.
    """
    gone: list[Gone] = []
    for key, entry in list(state["prs"].items()):
        if key in live:
            continue
        thread_id = entry.get("thread_id")
        if not thread_id:
            del state["prs"][key]
            continue
        url = entry.get("url", key)
        gone.append(Gone(key, url, thread_id, entry.get("thread_link")))
    return gone


def ack(state: State, key: str, marker: str, url: str, thread_id: str, thread_link: str | None) -> None:
    entry = state["prs"].setdefault(key, {})
    # Sending to the thread that already holds the proposal is a reconcile round.
    entry["rounds"] = entry.get("rounds", 0) + 1 if entry.get("thread_id") == thread_id else 0
    entry.update({"marker": marker, "url": url, "thread_id": thread_id})
    if thread_link:
        entry["thread_link"] = thread_link


def link(state: State, key: str, url: str, thread_id: str, thread_link: str | None) -> None:
    entry = state["prs"].setdefault(key, {})
    entry.update({"url": url, "thread_id": thread_id})
    if thread_link:
        entry["thread_link"] = thread_link


def collect(state: State, config: Config, now: datetime) -> Collected:
    data = fetch(config)
    out = Collected()
    collect_my_prs(data, state, config, now, out)
    collect_review_requests(data, state, config, now, out)
    collect_reviewed(data, state, config, now, out)
    collect_mentions(data, state, config, now, out)
    out.digest.sort(key=lambda row: row.waited_days, reverse=True)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    poll = sub.add_parser("poll")
    timing = poll.add_mutually_exclusive_group()
    timing.add_argument("--scheduled", action="store_true")
    timing.add_argument("--hourly", action="store_true")
    poll.add_argument("--peek", action="store_true", help="read-only: report without changing any PR state")
    sub.add_parser("seed")
    ack_cmd = sub.add_parser("ack")
    ack_cmd.add_argument("--key", required=True, type=str.strip)
    ack_cmd.add_argument("--marker", required=True, type=str.strip)
    ack_cmd.add_argument("--url", required=True, type=str.strip)
    ack_cmd.add_argument("--thread-id", required=True, type=str.strip)
    ack_cmd.add_argument("--thread-link", type=str.strip)
    link_cmd = sub.add_parser("link")
    link_cmd.add_argument("--key", required=True, type=str.strip)
    link_cmd.add_argument("--url", required=True, type=str.strip)
    link_cmd.add_argument("--thread-id", required=True, type=str.strip)
    link_cmd.add_argument("--thread-link", type=str.strip)
    for name in ("forget", "reset-rounds"):
        sub.add_parser(name).add_argument("--key", required=True, type=str.strip)
    mode_cmd = sub.add_parser("mode")
    mode_cmd.add_argument("action", choices=["show", "set", "clear"])
    mode_cmd.add_argument("--reviews", choices=["all", "existing", "off"])
    mode_cmd.add_argument("--my-prs", choices=["all", "comments", "off"])
    mode_cmd.add_argument("--mentions", choices=["on", "off"])
    mode_cmd.add_argument("--only", action="append", type=str.strip, help="a PR URL or thread id; repeat for more")
    mode_cmd.add_argument("--until", type=str.strip, help="YYYY-MM-DD, the first day the mode no longer applies")
    mode_cmd.add_argument("--note", type=str.strip)
    args = parser.parse_args()

    if args.cmd == "mode":
        if args.action == "set":
            MODE_FILE.write_text(json.dumps(mode_from_args(args), indent=2), encoding="utf-8")
        elif args.action == "clear":
            MODE_FILE.unlink(missing_ok=True)
        current, expired = load_mode(datetime.now().date())
        json.dump({"mode": current, "expired": expired}, sys.stdout, indent=2)
        return 0

    state = load_state()
    config = cast(Config, {**DEFAULT_CONFIG, **load_json(CONFIG_FILE, {})})

    if args.cmd == "ack":
        ack(state, args.key, args.marker, args.url, args.thread_id, args.thread_link)
        save_state(state)
        return 0

    if args.cmd == "link":
        link(state, args.key, args.url, args.thread_id, args.thread_link)
        save_state(state)
        return 0

    if args.cmd == "forget":
        state["prs"].pop(args.key, None)
        save_state(state)
        return 0

    if args.cmd == "reset-rounds":
        if args.key in state["prs"]:
            state["prs"][args.key]["rounds"] = 0
        save_state(state)
        return 0

    now = utcnow()
    if args.cmd == "poll" and args.scheduled:
        local = datetime.now()
        reason = daily_run_due(state, config, local)
        if reason:
            json.dump({"skipped": reason}, sys.stdout)
            return 0
        state["last_daily_run"] = local.date().isoformat()

    if args.cmd == "poll" and args.hourly:
        local = datetime.now()
        reason = interval_run_due(state, config, local)
        if reason:
            json.dump({"skipped": reason}, sys.stdout)
            return 0
        state["last_interval_run"] = local.isoformat(timespec="minutes")

    if args.cmd == "poll" and args.peek:
        # The brief must not consume activity that a full run still has to dispatch.
        if args.scheduled or args.hourly:
            save_state(state)
        scratch = cast(State, json.loads(json.dumps(state)))
        out = collect(scratch, config, now)
        json.dump({"digest": [asdict(d) for d in out.digest]}, sys.stdout, indent=2)
        return 0

    out = collect(state, config, now)
    gone = split_gone(state, out.live)

    if args.cmd == "seed":
        for item in out.items:
            state["prs"].setdefault(item.key, {}).update({"marker": item.marker, "url": item.url})
        save_state(state)
        print(f"seeded {len(out.items)} item(s)")
        return 0

    save_state(state)
    mode, expired = load_mode(datetime.now().date())
    routed, held = apply_mode(out.items, mode)
    json.dump({
        "mode": mode,
        "mode_expired": expired,
        "items": [asdict(i) for i in routed],
        "held": [h.as_json() for h in held],
        "gone": [asdict(g) for g in gone],
        "digest": [asdict(d) for d in out.digest],
    }, sys.stdout, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
