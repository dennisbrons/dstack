---
name: d-review
description: "Review a branch or a pull request with the code council, against its architecture record, its key requirements and the neighbouring features in the same theme. Works for the developer's own PRs, other people's PRs and internal review before a PR exists. Returns a verdict and a numbered list of checked comments. Use it for /d-review, whenever someone asks to review a PR, a branch or a diff, or when d-full-send or d-pr-watch needs a review."
license: MIT
compatibility: "Needs git, an authenticated GitHub CLI and the t3-code MCP server. Jira and Confluence through the Atlassian MCP server."
---

# d-review

Read [the rules](../d-mode/references/rules.md) first.

A review is only as good as the context it is checked against. A diff read alone tells you whether the code is tidy. Read with its record, its ticket and the work around it, it tells you whether the change is right.

## Modes

- **Internal.** A local branch, called by [d-full-send](../d-full-send/SKILL.md) before a PR exists. The findings go back to the builder.
- **PR.** Any PR. The output goes to the developer, or to [d-pr-watch](../d-pr-watch/SKILL.md) when it called this skill.

## 1. Get the code right

`git fetch origin` first. Diff against `origin/<base>`, never a local branch. For a stacked PR, the base is the branch below. Check out the PR head detached when the checkout belongs to someone else's work, and leave uncommitted changes untouched.

## 2. Gather the context

1. The PR title, description, commits and existing review threads, so you do not repeat what others said. When the PR is a cherry-pick, backport or port of another PR, list the original PR's threads that have no reply or fix first, and check whether this PR carries the same problem. A point nobody answered on the original is copied into every port.
2. The architecture record or tech spec the change implements, and its behaviours, plus the documents it links for testing, rollout and operations. Check the PR against their requirement IDs, because the people who wrote them will.
3. The Jira ticket and its epic. Derive the key requirements from them. If none are stated, propose a list and mark which ones are guesses.
4. Neighbouring work in the same theme: PRs that share the Jira key or the feature name, open PRs that change the same files (`gh pr list --state open --search <path>`), the author's own open PRs, sibling tickets under the epic, and related T3 threads. For each new exported type, route or field, compare its name and fields with the matches. Write the searches you ran and what they found into the report, or "none found", so the reader can tell a clean result from a skipped search. Note where this PR depends on them, conflicts with them or repeats them.

## 3. Run the council

Run [d-council](../d-council/SKILL.md) in code mode with the key requirements, at most five per seat. Give each seat the base and head SHAs and the commands to read the old version of a file: `git show origin/<base>:<path>` and `git diff origin/<base>...HEAD -- <path>`. Run the test guard from [d-tests](../d-tests/SKILL.md) and add its result.

Only comment on code the PR changed, unless unchanged code has a real bug, data loss or a security problem.

## 4. Report

Lead with the verdict: "sign off", "look at these points first" or "do not merge", and the gist in at most three lines. Then:

1. **Themes.** Group the findings into the two to four themes they belong to, such as "export paging", "error handling" or "fit with the filter refactor in #412". One line each.
2. **Comments.** A numbered list, worst first. For each: the file and line, the severity, whether it has council consensus, the proposed comment text and, for the developer only, why it matters. Use a question for an uncertain point. A point about production, a deployed release branch, the team's practice or another repo's automation is uncertain unless the report cites the check behind it: authors know their own system, and most pushback on these reviews came from such claims. Never tag people.
3. **Key requirements.** Each one, and whether it holds.
4. **Open questions** for the developer, numbered.

Drop nits. Keep blockers, shoulds and serious nits. The council's findings are the blockers and shoulds. Its polish list holds the candidate serious nits: keep the ones a maintainer would pay for leaving.

## Posting

Called by the developer: post nothing until they approve specific comments, then post exactly those, inline where GitHub allows and in the review body otherwise. Called by [d-pr-watch](../d-pr-watch/SKILL.md): return the list and let it apply its own rules. Never approve or request changes without the developer's word.
