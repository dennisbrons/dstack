from datetime import date
from pathlib import Path

import pr_watch
import pytest

URL = "https://github.com/acme/repo/pull/7"


def item(kind: pr_watch.Kind, reasons: list[str] | None = None, thread_id: str | None = None,
         url: str = URL) -> pr_watch.Item:
    return pr_watch.Item(
        key=f"{kind}:acme/repo#7", kind=kind, repo="acme/repo", number=7, url=url, title="t",
        head_ref="h", base_ref="main", marker="m", previous_marker=None, reasons=reasons or [],
        rounds=0, thread_id=thread_id, thread_link=None, thread_title="title",
        prompt_file="p", reconcile_file="r",
    )


def reason(entry: pr_watch.Item, mode: pr_watch.Mode) -> str | None:
    return pr_watch.held_reason(entry, mode)


def test_an_empty_mode_holds_reviews_and_routes_my_prs_and_mentions() -> None:
    assert reason(item("review-request", thread_id="t1"), {}) == "reviews off"
    assert reason(item("reviewed", thread_id="t1"), {}) == "reviews off"
    assert reason(item("my-pr", ["ci-failure"]), {}) is None
    assert reason(item("mention", ["mention"]), {}) is None


def test_reviews_all_routes_review_requests_and_reviewed_items() -> None:
    mode: pr_watch.Mode = {"reviews": "all"}
    assert reason(item("review-request"), mode) is None
    assert reason(item("reviewed"), mode) is None


def test_reviews_off_holds_review_requests_and_reviewed_items_but_not_my_prs() -> None:
    mode: pr_watch.Mode = {"reviews": "off"}
    assert reason(item("review-request", thread_id="t1"), mode) == "reviews off"
    assert reason(item("reviewed", thread_id="t1"), mode) == "reviews off"
    assert reason(item("my-pr", ["ci-failure"]), mode) is None


def test_reviews_existing_routes_only_reviews_that_already_have_a_thread() -> None:
    mode: pr_watch.Mode = {"reviews": "existing"}
    assert reason(item("review-request", thread_id="t1"), mode) is None
    assert reason(item("reviewed"), mode) == pr_watch.NO_REVIEW_THREAD


def test_my_prs_comments_routes_feedback_and_holds_ci_and_reviewer_nudges() -> None:
    mode: pr_watch.Mode = {"my_prs": "comments"}
    assert reason(item("my-pr", ["feedback", "ci-failure"]), mode) is None
    assert reason(item("my-pr", ["ci-failure"]), mode) == "only comments on my PRs"
    assert reason(item("my-pr", ["needs-reviewer"]), mode) == "only comments on my PRs"


def test_my_prs_off_holds_every_my_pr_item() -> None:
    assert reason(item("my-pr", ["feedback"]), {"my_prs": "off"}) == "my PRs off"


def test_mentions_off_holds_mentions_only() -> None:
    mode: pr_watch.Mode = {"mentions": False}
    assert reason(item("mention", ["mention"]), mode) == "mentions off"
    assert reason(item("my-pr", ["feedback"]), mode) is None


def test_only_matches_a_pr_url_or_a_thread_id_and_holds_the_rest() -> None:
    mode: pr_watch.Mode = {"only": [URL, "t9"]}
    assert reason(item("my-pr", ["feedback"]), mode) is None
    assert reason(item("my-pr", ["feedback"], thread_id="t9", url="https://github.com/acme/repo/pull/8"), mode) is None
    assert reason(item("my-pr", ["feedback"], url="https://github.com/acme/repo/pull/8"),
                  mode) == "not in the mode's only list"


def test_only_combines_with_the_other_limits() -> None:
    mode: pr_watch.Mode = {"only": [URL], "my_prs": "comments"}
    assert reason(item("my-pr", ["ci-failure"]), mode) == "only comments on my PRs"


def test_apply_mode_splits_items_and_keeps_the_held_item_whole() -> None:
    routed, held = pr_watch.apply_mode([item("my-pr", ["feedback"]), item("review-request")], {})
    assert [i.kind for i in routed] == ["my-pr"]
    assert held[0].as_json()["held"] == "reviews off"
    assert held[0].as_json()["prompt_file"] == "p"


@pytest.fixture
def mode_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "mode.json"
    monkeypatch.setattr(pr_watch, "MODE_FILE", path)
    return path


def test_a_mode_applies_before_its_until_date(mode_file: Path) -> None:
    mode_file.write_text('{"reviews": "off", "until": "2026-12-21"}', encoding="utf-8")
    mode, expired = pr_watch.load_mode(date(2026, 12, 20))
    assert (mode.get("reviews"), expired) == ("off", False)
    assert mode_file.exists()


def test_a_mode_expires_on_its_until_date_and_is_deleted(mode_file: Path) -> None:
    mode_file.write_text('{"reviews": "off", "until": "2026-12-21"}', encoding="utf-8")
    assert pr_watch.load_mode(date(2026, 12, 21)) == ({}, True)
    assert not mode_file.exists()


def test_no_mode_file_means_no_limits(mode_file: Path) -> None:
    assert pr_watch.load_mode(date(2026, 12, 21)) == ({}, False)
