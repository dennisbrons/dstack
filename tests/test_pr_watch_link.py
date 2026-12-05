import pr_watch

KEY = "my-pr:acme/repo#5"
URL = "https://github.com/acme/repo/pull/5"


def state(entry: pr_watch.PrEntry | None = None) -> pr_watch.State:
    return {
        "prs": {KEY: entry} if entry is not None else {},
        "last_daily_run": "",
        "last_interval_run": "",
        "notifications_since": "",
    }


def test_link_records_the_thread_of_a_pr_the_engine_did_not_track() -> None:
    current = state()
    pr_watch.link(current, KEY, URL, "t5", "link-5")
    assert current["prs"][KEY] == {"url": URL, "thread_id": "t5", "thread_link": "link-5"}


def test_link_leaves_the_handled_marker_and_rounds_alone() -> None:
    current = state({"marker": "stamp|head", "rounds": 2, "url": URL, "thread_id": "old"})
    pr_watch.link(current, KEY, URL, "t5", None)
    entry = current["prs"][KEY]
    assert (entry["marker"], entry["rounds"], entry["thread_id"]) == ("stamp|head", 2, "t5")
    assert "thread_link" not in entry


def test_a_linked_pr_that_goes_away_is_reported_so_its_thread_gets_closed_out() -> None:
    current = state()
    pr_watch.link(current, KEY, URL, "t5", "link-5")
    assert pr_watch.split_gone(current, set()) == [pr_watch.Gone(KEY, URL, "t5", "link-5")]
