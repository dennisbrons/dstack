from datetime import UTC, datetime
from pathlib import Path

import pr_watch
import pytest

ME = "me"
AUTHOR = "author"
URL = "https://github.com/acme/repo/pull/7"
KEY = "reviewed:acme/repo#7"
REQUEST_KEY = "review-request:acme/repo#7"
REVIEWED_HEAD = "aaa111"
NEW_HEAD = "bbb222"
REVIEW_AT = "2026-11-20T10:00:00Z"
BEFORE = "2026-11-19T10:00:00Z"
AFTER = "2026-11-21T10:00:00Z"
LATER = "2026-11-22T10:00:00Z"
NOW = datetime(2026, 11, 23, 10, tzinfo=UTC)


@pytest.fixture(autouse=True)
def outbox(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pr_watch, "OUTBOX_DIR", tmp_path)


def user(login: str) -> pr_watch.JsonObject:
    return {"__typename": "User", "login": login}


def review(login: str, state: str, at: str, body: str = "", head: str = REVIEWED_HEAD) -> pr_watch.JsonObject:
    return {"author": user(login), "state": state, "body": body, "submittedAt": at,
            "url": f"{URL}#review-{at}", "commit": {"oid": head}}


def comment(at: str, login: str = AUTHOR) -> pr_watch.JsonObject:
    return {"author": user(login), "createdAt": at}


def node(reviews: list[pr_watch.JsonObject], *, head: str = REVIEWED_HEAD,
         comments: list[pr_watch.JsonObject] | None = None, author: str = AUTHOR,
         draft: bool = False) -> pr_watch.JsonObject:
    return {
        "number": 7, "url": URL, "title": "Add export", "isDraft": draft, "createdAt": BEFORE,
        "headRefName": "feature/export", "baseRefName": "main", "headRefOid": head,
        "repository": {"nameWithOwner": "acme/repo"}, "author": {"login": author},
        "reviews": {"nodes": reviews},
        "comments": {"nodes": comments or []},
        "reviewThreads": {"nodes": []},
    }


def data(*reviewed: pr_watch.JsonObject, asked: list[pr_watch.JsonObject] | None = None) -> pr_watch.JsonObject:
    return {"viewer": {"login": ME}, "mine": {"nodes": []}, "asked": {"nodes": asked or []},
            "reviewed": {"nodes": list(reviewed)}}


def state(prs: dict[str, pr_watch.PrEntry] | None = None) -> pr_watch.State:
    return {"prs": prs or {}, "last_daily_run": "", "last_interval_run": "", "notifications_since": ""}


def run(source: pr_watch.JsonObject, current: pr_watch.State | None = None) -> pr_watch.Collected:
    out = pr_watch.Collected()
    pr_watch.collect_reviewed(source, current or state(), pr_watch.DEFAULT_CONFIG, NOW, out)
    return out


def test_a_first_appearance_with_a_push_after_my_review_routes() -> None:
    out = run(data(node([review(ME, "CHANGES_REQUESTED", REVIEW_AT)], head=NEW_HEAD)))
    assert [(i.key, i.marker, i.reasons) for i in out.items] == [(KEY, f"{NEW_HEAD}|", ["push since my review"])]
    assert out.digest[0].needs_action


def test_a_first_appearance_with_a_comment_after_my_review_routes() -> None:
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT, "why?")], comments=[comment(AFTER)])))
    assert [(i.marker, i.reasons) for i in out.items] == [(f"{REVIEWED_HEAD}|{AFTER}", ["feedback since my review"])]


def test_a_first_appearance_with_nothing_new_since_my_review_is_watched_without_routing() -> None:
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT, "why?")], comments=[comment(BEFORE)])))
    assert out.items == []
    assert KEY in out.live
    assert not out.digest[0].needs_action


def test_a_push_is_detected_by_head_whatever_the_commit_dates_say() -> None:
    # Commit dates come from the committer's clock, so the engine never reads them.
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT)], head=NEW_HEAD)))
    assert [i.key for i in out.items] == [KEY]


def test_activity_already_routed_does_not_route_again() -> None:
    current = state({KEY: {"marker": f"{NEW_HEAD}|{AFTER}", "url": URL, "thread_id": "t1"}})
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT)], head=NEW_HEAD, comments=[comment(AFTER)])), current)
    assert out.items == []


def test_a_reply_after_the_last_routed_activity_routes_to_the_same_thread() -> None:
    routed = f"{NEW_HEAD}|{AFTER}"
    current = state({KEY: {"marker": routed, "url": URL, "thread_id": "t1"}})
    later = node([review(ME, "COMMENTED", REVIEW_AT)], head=NEW_HEAD, comments=[comment(AFTER), comment(LATER)])
    out = run(data(later), current)
    assert [(i.marker, i.previous_marker, i.thread_id) for i in out.items] == [(f"{NEW_HEAD}|{LATER}", routed, "t1")]


def test_a_newer_review_of_mine_on_the_new_head_resets_what_counts_as_new() -> None:
    reviews = [review(ME, "CHANGES_REQUESTED", REVIEW_AT), review(ME, "COMMENTED", LATER, "still open", NEW_HEAD)]
    out = run(data(node(reviews, head=NEW_HEAD, comments=[comment(AFTER)])))
    assert out.items == []


def test_an_approved_pr_is_not_watched() -> None:
    reviews = [review(ME, "CHANGES_REQUESTED", REVIEW_AT), review(ME, "APPROVED", LATER)]
    out = run(data(node(reviews, head=NEW_HEAD)))
    assert out.items == []
    assert out.live == set()


def asked_node(reviewed: pr_watch.JsonObject) -> pr_watch.JsonObject:
    return {**reviewed, "timelineItems": {"nodes": [{"createdAt": BEFORE, "requestedReviewer": user(ME)}]}}


def run_with_request(source: pr_watch.JsonObject, current: pr_watch.State | None = None) -> pr_watch.Collected:
    out = pr_watch.Collected()
    pr_watch.collect_review_requests(source, current or state(), pr_watch.DEFAULT_CONFIG, NOW, out)
    pr_watch.collect_reviewed(source, current or state(), pr_watch.DEFAULT_CONFIG, NOW, out)
    return out


def test_a_reply_on_a_pr_that_still_requests_my_review_routes_to_the_review_thread() -> None:
    reviewed = node([review(ME, "COMMENTED", REVIEW_AT)], comments=[comment(AFTER)])
    current = state({REQUEST_KEY: {"marker": REVIEWED_HEAD, "url": URL, "thread_id": "t9", "thread_link": "link-9"}})
    out = run_with_request(data(reviewed, asked=[asked_node(reviewed)]), current)
    assert [(i.key, i.reasons, i.thread_id) for i in out.items] == [(KEY, ["feedback since my review"], "t9")]
    assert [(row.kind, row.needs_action) for row in out.digest] == [("review-request", True)]
    assert "new activity since my commented review" in out.digest[0].status


def test_a_push_on_a_pr_that_still_requests_my_review_is_left_to_the_review_request_kind() -> None:
    reviewed = node([review(ME, "COMMENTED", REVIEW_AT)], head=NEW_HEAD)
    current = state({REQUEST_KEY: {"marker": NEW_HEAD, "url": URL, "thread_id": "t9"}})
    out = run_with_request(data(reviewed, asked=[asked_node(reviewed)]), current)
    assert out.items == []
    assert [row.kind for row in out.digest] == ["review-request"]


def test_a_new_head_and_a_reply_on_a_requested_pr_wake_its_thread_once() -> None:
    reviewed = node([review(ME, "COMMENTED", REVIEW_AT)], head=NEW_HEAD, comments=[comment(AFTER)])
    current = state({REQUEST_KEY: {"marker": REVIEWED_HEAD, "url": URL, "thread_id": "t9"}})
    out = run_with_request(data(reviewed, asked=[asked_node(reviewed)]), current)
    assert [i.key for i in out.items] == [REQUEST_KEY]


def test_a_routed_reply_on_a_requested_pr_does_not_route_again_after_a_push() -> None:
    reviewed = node([review(ME, "COMMENTED", REVIEW_AT)], head=NEW_HEAD, comments=[comment(AFTER)])
    current = state({REQUEST_KEY: {"marker": NEW_HEAD, "url": URL, "thread_id": "t9"},
                     KEY: {"marker": f"{REVIEWED_HEAD}|{AFTER}", "url": URL, "thread_id": "t9"}})
    out = run_with_request(data(reviewed, asked=[asked_node(reviewed)]), current)
    assert out.items == []


def test_my_own_pr_is_left_to_the_my_pr_kind() -> None:
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT)], head=NEW_HEAD, author=ME)))
    assert out.live == set()


def test_the_review_request_thread_carries_over_to_the_follow_up() -> None:
    current = state({REQUEST_KEY: {"marker": REVIEWED_HEAD, "url": URL, "thread_id": "t9", "thread_link": "link-9"}})
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT)], head=NEW_HEAD)), current)
    assert [(i.thread_id, i.thread_link, i.previous_marker) for i in out.items] == [("t9", "link-9", None)]


def test_the_follow_up_prompt_names_my_review_and_its_head() -> None:
    out = run(data(node([review(ME, "CHANGES_REQUESTED", REVIEW_AT)], head=NEW_HEAD)))
    prompt = Path(out.items[0].prompt_file).read_text(encoding="utf-8")
    assert f"changes requested at {REVIEW_AT}" in prompt
    assert f"git log {REVIEWED_HEAD}..FETCH_HEAD" in prompt
    assert "{{" not in prompt


def test_a_mention_on_a_watched_pr_with_no_follow_up_this_run_is_not_suppressed(
        monkeypatch: pytest.MonkeyPatch) -> None:
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT)])))
    pull = {"state": "open", "base": {"repo": {"full_name": "acme/repo"}, "ref": "main"}, "number": 7,
            "html_url": URL, "title": "Add export", "user": {"login": AUTHOR},
            "head": {"ref": "feature/export", "sha": REVIEWED_HEAD}}
    api_url = "https://api.github.com/repos/acme/repo/pulls/7"
    monkeypatch.setattr(pr_watch, "mentioned_prs", lambda _state, _now: {api_url: (LATER, "mention")})
    monkeypatch.setattr(pr_watch, "gh_json", lambda _args: pull)
    monkeypatch.setattr(pr_watch, "latest_mention", lambda _pr, _me: LATER)
    pr_watch.collect_mentions(data(), state(), pr_watch.DEFAULT_CONFIG, NOW, out)
    assert [i.key for i in out.items] == ["mention:acme/repo#7"]
