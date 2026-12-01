"""Check a d-presentation deck in a headless browser and take a screenshot of every slide.

Usage: python check_deck.py <deck folder> [--shots <folder>] [--browser <path>]

Prints one line per layout problem and the screenshot paths. Exits 0 when the deck has
no layout problems, 1 when it has some, and 2 when no browser or no check result was found.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

WINDOW = "1440,810"
# Long enough for the font to load and, in a deck with Clawd, every tour to reach its last pose.
VIRTUAL_TIME_MS = 9000
END_OF_TOUR_MS = 30000

BROWSER_NAMES = ["chrome", "google-chrome", "chromium", "chromium-browser", "msedge", "microsoft-edge"]
BROWSER_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]

REPORT = re.compile(r'<pre id="deck-check"[^>]*>(.*?)</pre>', re.DOTALL)


@dataclass(frozen=True)
class CheckResult:
    slides: int
    problems: list[str]


class CheckError(Exception):
    pass


def find_browser(explicit: str | None) -> str:
    if explicit is not None:
        return explicit
    from_env = os.environ.get("DECK_BROWSER")
    if from_env:
        return from_env
    for name in BROWSER_NAMES:
        found = shutil.which(name)
        if found is not None:
            return found
    for path in BROWSER_PATHS:
        if Path(path).exists():
            return path
    raise CheckError("no Chrome, Chromium or Edge found; pass --browser or set DECK_BROWSER")


def headless(browser: str, *args: str) -> str:
    command = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--window-size={WINDOW}",
        f"--virtual-time-budget={VIRTUAL_TIME_MS}",
        *args,
    ]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=120, check=False)
    return done.stdout


def parse_report(dom: str) -> CheckResult:
    match = REPORT.search(dom)
    if match is None:
        raise CheckError("the deck wrote no check result; open it with ?check and read the console for a script error")
    raw = match.group(1).replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    data = json.loads(raw)
    return CheckResult(slides=int(data["slides"]), problems=[str(p) for p in data["problems"]])


def check(deck: Path, browser: str) -> CheckResult:
    index = deck.resolve() / "index.html"
    if not index.is_file():
        raise CheckError(f"{index} does not exist")
    return parse_report(headless(browser, "--dump-dom", f"{index.as_uri()}?check"))


def screenshots(deck: Path, browser: str, slides: int, out: Path) -> list[Path]:
    # The browser resolves --screenshot against its own working directory, not ours.
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    index = (deck.resolve() / "index.html").as_uri()
    shots = []
    for number in range(1, slides + 1):
        shot = out / f"s{number}.png"
        headless(browser, f"--screenshot={shot}", f"{index}?still&end&at={END_OF_TOUR_MS}#{number}")
        shots.append(shot)
    return shots


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--shots", type=Path, help="screenshot folder, default <deck>/shots")
    parser.add_argument("--browser")
    parser.add_argument("--no-shots", action="store_true")
    args = parser.parse_args(argv)
    try:
        browser = find_browser(args.browser)
        result = check(args.deck, browser)
    except CheckError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    for problem in result.problems:
        print(problem)
    if not args.no_shots:
        for shot in screenshots(args.deck, browser, result.slides, args.shots or args.deck / "shots"):
            print(f"screenshot: {shot.resolve()}")
    print(f"{result.slides} slides, {len(result.problems)} layout problems")
    return 1 if result.problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
