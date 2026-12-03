import pr_watch
import pytest


@pytest.mark.parametrize("kind", ["my-pr", "review-request", "reviewed", "mention"])
def test_every_pr_prompt_keeps_a_ledger_per_pr(kind: str) -> None:
    prompt = pr_watch.fill(kind, {"repo": "owner/name", "number": "7"})
    assert "~/.claude/pr-watch/ledgers/owner/name/7.md" in prompt
    assert "never posted anywhere" in prompt
