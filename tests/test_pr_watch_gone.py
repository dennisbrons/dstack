import pr_watch

LIVE_KEY = "my-pr:acme/repo#1"
GONE_KEY = "review-request:acme/repo#2"
UNTRACKED_KEY = "mention:acme/repo#3"


def state() -> pr_watch.State:
    return {
        "prs": {
            LIVE_KEY: {"url": "https://github.com/acme/repo/pull/1", "thread_id": "t1"},
            GONE_KEY: {"url": "https://github.com/acme/repo/pull/2", "thread_id": "t2", "thread_link": "link-2"},
            UNTRACKED_KEY: {"url": "https://github.com/acme/repo/pull/3"},
        },
        "last_daily_run": "",
        "last_interval_run": "",
        "notifications_since": "",
    }


def test_a_pr_that_is_no_longer_live_is_reported_with_its_thread() -> None:
    gone = pr_watch.split_gone(state(), {LIVE_KEY})
    assert gone == [pr_watch.Gone(GONE_KEY, "https://github.com/acme/repo/pull/2", "t2", "link-2")]


def test_a_live_pr_is_never_reported_as_gone() -> None:
    gone = pr_watch.split_gone(state(), {LIVE_KEY, GONE_KEY, UNTRACKED_KEY})
    assert gone == []


def test_a_gone_pr_without_a_thread_is_dropped_from_state_and_not_reported() -> None:
    current = state()
    gone = pr_watch.split_gone(current, {LIVE_KEY})
    assert UNTRACKED_KEY not in current["prs"]
    assert all(entry.key != UNTRACKED_KEY for entry in gone)


def test_a_gone_pr_with_a_thread_stays_in_state_until_forget() -> None:
    current = state()
    pr_watch.split_gone(current, {LIVE_KEY})
    assert GONE_KEY in current["prs"]
