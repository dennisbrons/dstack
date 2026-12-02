from datetime import UTC, datetime
from pathlib import Path

import pr_watch
import pytest

ME = "me"
URL = "https://github.com/acme/repo/pull/9"
OPENED = "2026-11-20T10:00:00Z"
BOT_AT = "2026-11-21T10:00:00Z"
REPLY_AT = "2026-11-21T12:00:00Z"
NOW = datetime(2026, 11, 23, 10, tzinfo=UTC)


@pytest.fixture(autouse=True)
def outbox(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pr_watch, "OUTBOX_DIR", tmp_path)


def author(login: str, typename: str = "User") -> pr_watch.JsonObject:
    return {"__typename": typename, "login": login}


def thread(*comments: pr_watch.JsonObject, resolved: bool = False) -> pr_watch.JsonObject:
    return {"isResolved": resolved, "comments": {"nodes": list(comments)}}


def bot_comment() -> pr_watch.JsonObject:
    return {"author": author("copilot-pull-request-reviewer", "Bot"), "createdAt": BOT_AT}


def my_reply() -> pr_watch.JsonObject:
    return {"author": author(ME), "createdAt": REPLY_AT}


def my_pr(*threads: pr_watch.JsonObject) -> pr_watch.JsonObject:
    return {
        "number": 9, "url": URL, "title": "Remove old scopes", "isDraft": False, "createdAt": OPENED,
        "headRefName": "chore/scopes", "baseRefName": "main", "headRefOid": "abc123",
        "repository": {"nameWithOwner": "acme/repo"}, "author": {"login": ME},
        "reviewDecision": "APPROVED",
        "reviewRequests": {"nodes": []},
        "commits": {"nodes": [{"commit": {"committedDate": OPENED, "statusCheckRollup": None}}]},
        "reviews": {"nodes": []},
        "comments": {"nodes": []},
        "reviewThreads": {"nodes": list(threads)},
    }


def digest_row(node: pr_watch.JsonObject) -> pr_watch.DigestRow:
    source = {"viewer": {"login": ME}, "mine": {"nodes": [node]}}
    out = pr_watch.Collected()
    pr_watch.collect_my_prs(source, {"prs": {}, "last_daily_run": "", "last_interval_run": "",
                                     "notifications_since": ""}, pr_watch.DEFAULT_CONFIG, NOW, out)
    [row] = out.digest
    return row


def test_an_open_bot_thread_i_never_answered_puts_my_pr_on_the_waiting_list() -> None:
    row = digest_row(my_pr(thread(bot_comment())))
    assert row.needs_action
    assert "1 bot thread(s) with no reply" in row.status
    assert row.waiting_since == BOT_AT


def test_a_bot_thread_i_replied_to_is_not_waiting_on_me() -> None:
    row = digest_row(my_pr(thread(bot_comment(), my_reply())))
    assert not row.needs_action
    assert "bot thread" not in row.status


def test_a_resolved_bot_thread_is_not_waiting_on_me() -> None:
    row = digest_row(my_pr(thread(bot_comment(), resolved=True)))
    assert not row.needs_action


def test_a_bot_thread_does_not_wake_the_pr_thread() -> None:
    source = {"viewer": {"login": ME}, "mine": {"nodes": [my_pr(thread(bot_comment()))]}}
    out = pr_watch.Collected()
    pr_watch.collect_my_prs(source, {"prs": {}, "last_daily_run": "", "last_interval_run": "",
                                     "notifications_since": ""}, pr_watch.DEFAULT_CONFIG, NOW, out)
    assert out.items == []
