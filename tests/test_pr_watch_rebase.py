import pr_watch
import pytest


@pytest.mark.parametrize("kind", ["my-pr", "review-request", "reviewed", "mention"])
def test_every_pr_prompt_says_to_rebase_onto_the_prs_own_base(kind: str) -> None:
    prompt = pr_watch.fill(kind, {"base_ref": "feature/below"})
    assert "rebase onto `origin/feature/below`" in prompt
    assert "--force-with-lease" in prompt
    assert "never merge the base in" in prompt
