import shutil
from pathlib import Path

import check_deck
import pytest

TEMPLATE = Path(__file__).resolve().parents[1] / "skills" / "d-presentation" / "assets" / "deck"


def find_browser_or_none() -> str | None:
    try:
        return check_deck.find_browser(None)
    except check_deck.CheckError:
        return None


BROWSER = find_browser_or_none()
needs_browser = pytest.mark.skipif(BROWSER is None, reason="no headless Chrome or Edge on this machine")


def test_parse_report_reads_problems_with_html_entities() -> None:
    dom = '<body><pre id="deck-check" hidden="">{&quot;slides&quot;:2,&quot;problems&quot;:["slide 1: a &amp; b"]}</pre></body>'
    assert check_deck.parse_report(dom) == check_deck.CheckResult(slides=2, problems=["slide 1: a & b"])


def test_parse_report_without_a_result_is_an_error() -> None:
    with pytest.raises(check_deck.CheckError):
        check_deck.parse_report("<body></body>")


def test_missing_deck_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(check_deck.CheckError):
        check_deck.check(tmp_path, "unused")


def test_main_exits_2_without_a_browser(tmp_path: Path) -> None:
    assert check_deck.main([str(tmp_path), "--browser", str(tmp_path / "no-browser.exe"), "--no-shots"]) == 2


@pytest.fixture
def deck(tmp_path: Path) -> Path:
    copy = tmp_path / "deck"
    shutil.copytree(TEMPLATE, copy)
    return copy


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def problems_of(deck: Path) -> list[str]:
    assert BROWSER is not None
    return check_deck.check(deck, BROWSER).problems


@needs_browser
def test_template_has_no_layout_problems(deck: Path) -> None:
    result = check_deck.check(deck, str(BROWSER))
    assert result.slides == 6
    assert result.problems == []


@needs_browser
def test_text_wider_than_its_box_is_reported(deck: Path) -> None:
    edit(
        deck / "content.js",
        'title: "Search", lines: ["find a book"]',
        'title: "Search the whole catalogue", lines: ["find a book"]',
    )
    assert problems_of(deck) == ['slide 2: the text "Search the whole catalogue" is wider than its box']


@needs_browser
def test_shape_outside_the_drawing_is_reported(deck: Path) -> None:
    edit(deck / "content.js", '{ kind: "box", x: 1000, y: 150, w: 180,', '{ kind: "box", x: 1100, y: 150, w: 180,')
    assert 'slide 2: the box "Deliver" leaves the 1200 by 560 drawing' in problems_of(deck)


@needs_browser
def test_title_on_two_lines_is_reported(deck: Path) -> None:
    edit(
        deck / "index.html",
        "<h1>A buyer now pays on one page</h1>",
        "<h1>A buyer now pays on one page instead of walking through three separate pages first</h1>",
    )
    assert any(p.startswith("slide 3: the title") and "wraps" in p for p in problems_of(deck))


@needs_browser
def test_missing_scene_is_reported(deck: Path) -> None:
    edit(deck / "index.html", 'data-scene="fixes"', 'data-scene="bugs"')
    assert problems_of(deck) == ['slide 5: SCENES has no scene named "bugs"']


@needs_browser
def test_clawd_without_its_tour_is_reported(deck: Path) -> None:
    edit(
        deck / "index.html",
        '<p class="eyebrow">3 · Bugs</p>',
        '<span class="clawd" data-clawd data-tour="bugs"></span><p class="eyebrow">3 · Bugs</p>',
    )
    assert problems_of(deck) == ['slide 5: TOURS has no tour named "bugs"']


@needs_browser
def test_a_click_that_shows_nothing_is_reported(deck: Path) -> None:
    edit(deck / "content.js", 'text: "deleted", step: 2 }', 'text: "deleted", step: 4 }')
    assert problems_of(deck) == ["slide 3: nothing appears on step 3, so that click does nothing"]


@needs_browser
def test_circle_outside_the_drawing_is_reported(deck: Path) -> None:
    edit(deck / "content.js", "  fixes: [", '  fixes: [ { kind: "circle", x: 1180, y: 300, r: 60, fill: "blue" },')
    assert problems_of(deck) == ['slide 5: the circle "circle" leaves the 1200 by 560 drawing']


@needs_browser
def test_screenshots_cover_every_slide(deck: Path, tmp_path: Path) -> None:
    shots = check_deck.screenshots(deck, str(BROWSER), 2, tmp_path / "shots")
    assert [shot.name for shot in shots] == ["s1.png", "s2.png"]
    assert all(shot.stat().st_size > 0 for shot in shots)


@needs_browser
def test_card_that_grows_off_the_slide_is_reported(deck: Path) -> None:
    long_quote = '<p class="quote">' + "Your bank declined the card, so try another one. " * 12 + "</p>"
    edit(deck / "index.html", '<p class="quote">Your bank declined the card.</p>', long_quote)
    assert 'slide 4: the div.card "Now" runs off the slide' in problems_of(deck)


@needs_browser
def test_screenshots_land_in_a_relative_folder(deck: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    shots = check_deck.screenshots(deck, str(BROWSER), 1, Path("relative-shots"))
    assert shots[0].is_absolute()
    assert (tmp_path / "relative-shots" / "s1.png").stat().st_size > 0


@needs_browser
def test_heading_in_another_tones_color_is_reported(deck: Path) -> None:
    edit(deck / "index.html", "<h2>Before</h2>", '<h2 style="color: #2b8a3e">Before</h2>')
    assert problems_of(deck) == ['slide 4: the text "Before" is colored, but not in the red tone of its card']


@needs_browser
def test_low_contrast_text_is_reported(deck: Path) -> None:
    edit(
        deck / "index.html",
        '<p class="lede">Each line says what works now.</p>',
        '<p class="lede" style="color: #cccccc">Each line says what works now.</p>',
    )
    assert problems_of(deck) == [
        'slide 5: the text "Each line says what works now." has contrast 1.5 on its background, below 4.5'
    ]
