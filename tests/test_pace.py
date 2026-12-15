from datetime import UTC, datetime, timedelta

import pace

NOW = datetime(2026, 12, 15, 10, 0, tzinfo=UTC)


def cache(used: float, minutes_left: int, checked_ago: int = 1) -> dict[str, object]:
    return {
        "usageLimits": {
            "checkedAt": (NOW - timedelta(minutes=checked_ago)).isoformat(),
            "windows": [
                {
                    "id": "seven_day",
                    "windowDurationMins": 10080,
                    "usedPercent": 99,
                    "resetsAt": (NOW + timedelta(days=6)).isoformat(),
                },
                {
                    "id": "five_hour",
                    "windowDurationMins": 300,
                    "usedPercent": used,
                    "resetsAt": (NOW + timedelta(minutes=minutes_left)).isoformat(),
                },
            ],
        }
    }


def test_over_pace_is_low() -> None:
    result = pace.pick(cache(used=60, minutes_left=180), NOW)
    assert result.effort == "low"
    assert result.elapsed_percent == 40.0


def test_on_pace_is_medium_and_weekly_window_is_ignored() -> None:
    assert pace.pick(cache(used=30, minutes_left=180), NOW).effort == "medium"


def test_close_to_reset_with_plenty_left_is_high() -> None:
    assert pace.pick(cache(used=50, minutes_left=30), NOW).effort == "high"


def test_close_to_reset_with_little_left_is_low() -> None:
    assert pace.pick(cache(used=95, minutes_left=20), NOW).effort == "low"


def test_far_from_reset_with_plenty_left_is_medium() -> None:
    assert pace.pick(cache(used=10, minutes_left=31), NOW).effort == "medium"


def test_stale_cache_gives_no_effort() -> None:
    result = pace.pick(cache(used=90, minutes_left=180, checked_ago=16), NOW)
    assert result.effort is None
    assert result.reason.startswith("stale")


def test_missing_window_or_cache_gives_no_effort() -> None:
    assert pace.pick({"usageLimits": {"checkedAt": NOW.isoformat(), "windows": []}}, NOW).effort is None
    assert pace.pick(None, NOW).effort is None


def test_reads_t3_utc_timestamps_with_z_suffix() -> None:
    raw = cache(used=60, minutes_left=180)
    limits = raw["usageLimits"]
    assert isinstance(limits, dict)
    limits["checkedAt"] = "2026-12-15T09:59:00.000Z"
    assert pace.pick(raw, NOW).effort == "low"
