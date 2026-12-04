My pull request {{url}} ("{{title}}", branch `{{head_ref}}` into `{{base_ref}}`) needs a response. Triggers: {{reasons}}. Failing checks on head `{{head_sha}}`: {{failing_checks}}. PR watch last handled `{{previous_marker}}` (feedback stamp, then the head that had failing CI; "none" means never).

Handle it as the rules at the end of this message allow: act on what has council consensus, ask me the real questions, skip true nits.

1. {{>related-threads}} The thread that created this PR knows why the code looks the way it does.
2. Get the code. If this checkout is the repo, `git fetch origin` and check out the PR head (`gh pr checkout {{number}}`). If the branch is already checked out in another worktree, use `git fetch origin pull/{{number}}/head && git checkout --detach FETCH_HEAD` instead, and push with `git push origin HEAD:{{head_ref}}`. If this is a scratch folder, `gh repo clone {{repo}}` into it first.
3. Read every review, inline thread and PR comment (`gh pr view {{number}} --repo {{repo}} --comments`, and `gh api repos/{{repo}}/pulls/{{number}}/comments` for inline threads). Note which threads are already resolved or outdated.
4. If checks are failing, find the cause from the logs (`gh pr checks {{number}} --repo {{repo}}`, then `gh run view <run-id> --repo {{repo}} --log-failed`). Decide whether the PR caused it or whether it is flaky or unrelated, with the log lines that show it.
5. Read the context:
{{>jira-spec}}
   Also read the architecture record the PR implements, if its description links one.
6. Run d-council in code mode (`~/.claude/skills/d-council/SKILL.md`) on the feedback, sized by its table: one seat for a single small fix, more when the feedback touches contracts, tests or several areas. Give the chair the PR, the diff against `origin/{{base_ref}}`, every unresolved comment, the CI findings, the ticket, the spec and the decisions from related threads. For each comment, each seat decides agree, partly agree or disagree, with the reason tied to the code, the ticket or the spec. A reviewer's request is not right because a reviewer made it.
7. For each unresolved thread from a person, act, ask or skip as the rules below say. Every thread from a person gets an answer, either posted by you or drafted for me. Open bot threads get the same check: a bot's point that holds is a finding like any other, and one that does not gets a reply with the reason, so a reviewer sees it was read. For each fix you make, run the test guard from `~/.claude/skills/d-tests/SKILL.md` and the repo's checks before you push. After the last push, reread the PR description and fix every line the new commits made false. Reviewers read the description first, and a stale one costs a review round.
8. If the triggers include needs-reviewer, follow the reviewer section below. Never send the Slack message yourself.

{{nudge_block}}

{{>autonomy}}

{{>closing}}
