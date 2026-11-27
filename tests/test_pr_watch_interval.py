from datetime import datetime

import pr_watch
import pytest

MONDAY_TEN = datetime(2026, 11, 23, 10, 0)
SATURDAY_TEN = datetime(2026, 11, 28, 10, 0)


def state(last_interval_run: str = "") -> pr_watch.State:
    return {"prs": {}, "last_daily_run": "", "last_interval_run": last_interval_run, "notifications_since": ""}


def config(interval_minutes: int = 60) -> pr_watch.Config:
    return {**pr_watch.DEFAULT_CONFIG, "interval_minutes": interval_minutes}


def test_first_run_on_a_workday_during_working_hours_is_due() -> None:
    assert pr_watch.interval_run_due(state(), config(), MONDAY_TEN) is None


def test_weekend_is_skipped() -> None:
    assert pr_watch.interval_run_due(state(), config(), SATURDAY_TEN) == "not a workday"


@pytest.mark.parametrize("clock", [datetime(2026, 11, 23, 7, 59), datetime(2026, 11, 23, 19, 0)])
def test_outside_working_hours_is_skipped(clock: datetime) -> None:
    assert pr_watch.interval_run_due(state(), config(), clock) == "outside 08:00 to 19:00"


def test_run_within_the_interval_is_skipped() -> None:
    reason = pr_watch.interval_run_due(state("2026-11-23T09:30"), config(), MONDAY_TEN)
    assert reason == "last run 30 minutes ago"


def test_run_a_little_early_still_counts_as_due() -> None:
    assert pr_watch.interval_run_due(state("2026-11-23T09:03"), config(), MONDAY_TEN) is None


def test_run_after_the_interval_is_due() -> None:
    assert pr_watch.interval_run_due(state("2026-11-23T08:59"), config(), MONDAY_TEN) is None


def test_interval_comes_from_config() -> None:
    reason = pr_watch.interval_run_due(state("2026-11-23T09:00"), config(interval_minutes=120), MONDAY_TEN)
    assert reason == "last run 60 minutes ago"
