from datetime import UTC, datetime
from pathlib import Path

import pr_watch
import pytest

ME = "me"
AUTHOR = "author"
URL = "https://github.com/acme/repo/pull/7"
KEY = "reviewed:acme/repo#7"
REQUEST_KEY = "review-request:acme/repo#7"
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


def review(login: str, state: str, at: str, body: str = "") -> pr_watch.JsonObject:
    return {"author": user(login), "state": state, "body": body, "submittedAt": at, "url": f"{URL}#review-{at}"}


def node(reviews: list[pr_watch.JsonObject], *, commit_at: str = BEFORE, committer: str = AUTHOR,
         comments: list[pr_watch.JsonObject] | None = None, author: str = AUTHOR,
         draft: bool = False) -> pr_watch.JsonObject:
    return {
        "number": 7, "url": URL, "title": "Add export", "isDraft": draft, "createdAt": BEFORE,
        "headRefName": "feature/export", "baseRefName": "main", "headRefOid": "abc123",
        "repository": {"nameWithOwner": "acme/repo"}, "author": {"login": author},
        "commits": {"nodes": [{"commit": {"committedDate": commit_at, "author": {"user": {"login": committer}}}}]},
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
    out = run(data(node([review(ME, "CHANGES_REQUESTED", REVIEW_AT)], commit_at=AFTER)))
    assert [(i.key, i.marker) for i in out.items] == [(KEY, AFTER)]
    assert out.digest[0].needs_action


def test_a_first_appearance_with_a_comment_after_my_review_routes() -> None:
    comment = {"author": user(AUTHOR), "createdAt": AFTER}
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT, "why?")], comments=[comment])))
    assert [i.key for i in out.items] == [KEY]


def test_a_first_appearance_with_nothing_new_since_my_review_is_watched_without_routing() -> None:
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT, "why?")])))
    assert out.items == []
    assert KEY in out.live
    assert not out.digest[0].needs_action


def test_my_own_push_after_my_review_does_not_route() -> None:
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT)], commit_at=AFTER, committer=ME)))
    assert out.items == []


def test_activity_already_routed_does_not_route_again() -> None:
    current = state({KEY: {"marker": AFTER, "url": URL, "thread_id": "t1"}})
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT)], commit_at=AFTER)), current)
    assert out.items == []


def test_newer_activity_than_the_last_routed_one_routes_to_the_same_thread() -> None:
    current = state({KEY: {"marker": AFTER, "url": URL, "thread_id": "t1"}})
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT)], commit_at=LATER)), current)
    assert [(i.marker, i.previous_marker, i.thread_id) for i in out.items] == [(LATER, AFTER, "t1")]


def test_a_newer_review_of_mine_resets_what_counts_as_new() -> None:
    reviews = [review(ME, "CHANGES_REQUESTED", REVIEW_AT), review(ME, "COMMENTED", LATER, "still open")]
    out = run(data(node(reviews, commit_at=AFTER)))
    assert out.items == []


def test_an_approved_pr_is_not_watched() -> None:
    reviews = [review(ME, "CHANGES_REQUESTED", REVIEW_AT), review(ME, "APPROVED", LATER)]
    out = run(data(node(reviews, commit_at=LATER)))
    assert out.items == []
    assert out.live == set()


def test_a_pr_that_still_requests_my_review_is_left_to_the_review_request_kind() -> None:
    reviewed = node([review(ME, "COMMENTED", REVIEW_AT)], commit_at=AFTER)
    out = run(data(reviewed, asked=[reviewed]))
    assert out.live == set()


def test_my_own_pr_is_left_to_the_my_pr_kind() -> None:
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT)], commit_at=AFTER, author=ME)))
    assert out.live == set()


def test_the_review_request_thread_carries_over_to_the_follow_up() -> None:
    current = state({REQUEST_KEY: {"marker": "abc123", "url": URL, "thread_id": "t9", "thread_link": "link-9"}})
    out = run(data(node([review(ME, "COMMENTED", REVIEW_AT)], commit_at=AFTER)), current)
    assert [(i.thread_id, i.thread_link, i.previous_marker) for i in out.items] == [("t9", "link-9", None)]


def test_the_follow_up_prompt_names_my_review() -> None:
    out = run(data(node([review(ME, "CHANGES_REQUESTED", REVIEW_AT)], commit_at=AFTER)))
    prompt = Path(out.items[0].prompt_file).read_text(encoding="utf-8")
    assert f"changes requested at {REVIEW_AT}" in prompt
    assert "{{" not in prompt
