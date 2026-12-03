import pr_watch
import pytest


def pr(title: str, head_ref: str = "fix-upload") -> pr_watch.Pr:
    return pr_watch.Pr(repo="owner/my-service", number=7, url="https://example.test/7", title=title,
                       author="someone", head_ref=head_ref, base_ref="main", head_sha="abc")


@pytest.mark.parametrize("title", ["[ABC-12] Retry failed uploads", "ABC-12: Retry failed uploads",
                                   "fix(upload): Retry failed uploads (ABC-12)"])
def test_title_puts_the_topic_first_and_the_jira_key_and_number_last(title: str) -> None:
    assert pr_watch.thread_title("my-pr", pr(title)) == "🛠️ ✏️ Retry failed uploads ABC-12 my-service#7"


def test_jira_key_from_the_branch_alone_still_goes_at_the_back() -> None:
    title = pr_watch.thread_title("mention", pr("Retry failed uploads", head_ref="feature/abc-12-retry"))
    assert title == "🛠️ 🔍 Retry failed uploads ABC-12 my-service#7"


def test_a_title_that_is_only_a_key_keeps_the_original() -> None:
    assert pr_watch.title_topic("ABC-12") == "ABC-12"


@pytest.mark.parametrize("template", ["my-pr", "review-request", "reviewed", "mention", "reconcile", "cap"])
def test_every_pr_prompt_and_wake_up_tells_the_thread_its_title_format(template: str) -> None:
    prompt = pr_watch.fill(template, {"kind_emoji": "🔍", "title_tail": "ABC-12 my-service#7"})
    assert "`<state> 🔍 <topic> ABC-12 my-service#7`" in prompt
    assert "Thread titles" in prompt
