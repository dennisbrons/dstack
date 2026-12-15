"""Pick the dstack effort from the pace of the Claude five-hour usage window that T3 caches."""

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal

Effort = Literal["low", "medium", "high"]

CACHE = Path.home() / ".t3" / "caches" / "claudeAgent.json"
WINDOW_ID = "five_hour"
MAX_AGE = timedelta(minutes=15)
HIGH_MAX_MINUTES_LEFT = 30
HIGH_MAX_USED_PERCENT = 50


@dataclass(frozen=True)
class Pace:
    effort: Effort | None
    reason: str
    used_percent: float | None = None
    elapsed_percent: float | None = None
    minutes_left: int | None = None
    resets_at: str | None = None


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value)


def pick(cache: object, now: datetime) -> Pace:
    if not isinstance(cache, dict):
        return Pace(None, "no cache")
    limits = cache.get("usageLimits")
    if not isinstance(limits, dict) or not isinstance(limits.get("checkedAt"), str):
        return Pace(None, "no usage limits in cache")
    if now - parse_time(limits["checkedAt"]) > MAX_AGE:
        return Pace(None, f"stale: checked at {limits['checkedAt']}")
    windows = limits.get("windows")
    window = (
        next(
            (w for w in windows if isinstance(w, dict) and w.get("id") == WINDOW_ID),
            None,
        )
        if isinstance(windows, list)
        else None
    )
    if window is None:
        return Pace(None, f"no {WINDOW_ID} window")
    used = window.get("usedPercent")
    resets = window.get("resetsAt")
    duration = window.get("windowDurationMins")
    if not isinstance(used, (int, float)) or not isinstance(resets, str) or not isinstance(duration, int):
        return Pace(None, f"incomplete {WINDOW_ID} window")

    left = parse_time(resets) - now
    minutes_left = max(0, int(left.total_seconds() // 60))
    elapsed = min(100.0, max(0.0, 100 * (1 - left.total_seconds() / (duration * 60))))

    def result(effort: Effort, reason: str) -> Pace:
        return Pace(effort, reason, float(used), round(elapsed, 1), minutes_left, resets)

    if minutes_left <= HIGH_MAX_MINUTES_LEFT and used <= HIGH_MAX_USED_PERCENT:
        return result("high", f"{minutes_left} min to reset with {100 - used:.0f}% left")
    progress = f"used {used:.0f}% with {elapsed:.0f}% of the window passed"
    return result("low" if used > elapsed else "medium", progress)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=CACHE)
    args = parser.parse_args()
    try:
        cache: object = json.loads(args.cache.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        cache = None
    print(json.dumps(asdict(pick(cache, datetime.now(UTC)))))


if __name__ == "__main__":
    main()
