---
name: d-full-send
description: "Plan and build an approved architecture record: write the detailed plan, lock the critical tests, build each PR so it matches the record, guard the tests, verify on the real system, run the code council and return draft PRs. Also runs the bug route under an existing record. Use it for /d-full-send, after d-architect sign-off, or when the developer says build it, ship it, or fix this bug properly."
license: MIT
compatibility: "Needs T3 Code with the t3-code MCP server, git and an authenticated GitHub CLI."
---

# d-full-send

Read [the rules](../d-mode/references/rules.md) first.

This is the second level of planning and the build. The architecture record says what and why. This skill decides how and in which PRs, and then does it. The record is the source of truth throughout, so every step checks itself against the record and not against the existing code.

## 1. Preflight

1. Find the record and the work folder. Check that the record's Status line reads `approved`. If not, stop and say the record needs sign-off.
2. Bug route: find the approved record or spec of the feature the bug breaks. If the fix would change a behaviour in the record, it is an amendment: go to [d-architect](../d-architect/SKILL.md) first.

## 2. Plan

Write `<work folder>/plan.md` from [the plan format](references/plan.md). Split the work into a few large PRs, each one shippable on its own, stacked when one builds on another. Map every behaviour and every decision to the PR that delivers it. A plan that adds a contract, a dependency or a behaviour the record does not have contradicts the record, so take it to the developer instead of building it.

Size the council for this build with the table in [d-council](../d-council/SKILL.md), once for the plan as a whole and once per PR, and write the sizes into `plan.md`. Each later council call in this build, in plan, tests and code mode, passes the PR's size. A one-line config fix then gets one reviewer while a contract change in the same build gets two seats with two focuses each.

Run [d-council](../d-council/SKILL.md) in plan mode at the plan's size. The plan needs no sign-off unless it contradicts the record.

## 3. Lock the tests

Run the write-and-lock part of [d-tests](../d-tests/SKILL.md) for each PR's critical behaviours. The developer confirms the critical tests before the build starts. On the bug route, the lock is one test that reproduces the bug and fails.

## 4. Build

Before every builder launch, including a restart or a "build it" later in the same thread, read the record's Status line again. If it does not read `approved`, do not launch: say the record needs sign-off. A build on an unsettled design is the most expensive way to find out it was wrong.

For each PR, in plan order, start a builder with `t3_thread_launch` in its own worktree from the PR's base, or build it inline when the plan says so. Give the builder [the build brief](references/build-brief.md). The builder:

- makes the locked tests pass without changing them,
- moves every caller to the record's shape and deletes the old path in the same PR, with no shims and no parallel old and new code,
- adds tests freely, and changes an existing test only with a `Test-change` trailer that cites a behaviour, a decision or a bug,
- stops and reports when the record turns out wrong, instead of working around it.

When a builder reports a wrong record, pause the build and go to [d-architect](../d-architect/SKILL.md) with the evidence.

## 5. Check

For each PR, after the builder hands back:

1. Run the guard part of [d-tests](../d-tests/SKILL.md). Red lines go to the developer.
2. Run the repo's checks: build, the full test suite, lint, format and type check. Fix what the change broke. Read the runner's pass and fail counts as well as its exit code, because some runners exit 0 with failures.
3. Break each critical behaviour once: make the smallest edit to the implementation that breaks it, run its locked test, write the test that failed into `<work folder>/verify.md`, then restore the code. A critical test that stays green under that edit cannot fail, so rewrite it with the developer.
4. Name the CI job that runs each critical test, and link a green run of this PR's head that ran it. A test behind a skip flag or an env var that CI does not set, or a file the CI of this branch does not pick up, counts as not run. A CI fix on a PR based on `main` does not cover test files that exist only on this branch.
5. Run the repo's own agent reviewers and evals when it has them.
6. Verify on the real system: run every behaviour the PR delivers through the product, the CLI or the API, and record what happened in `<work folder>/verify.md`. A green unit test does not show that the feature works. Say plainly what you could not verify.
7. Run [d-review](../d-review/SKILL.md) in internal mode on the PR. Send accepted findings back to the builder, then check again.

## 6. Deliver

Open each PR as a draft with `gh pr create --draft --assignee @me`. Write the description with the unslop skill from the final branch, after the last fix, so it describes the code that ships: the problem, the record it implements with a link, one diagram of the change, the critical behaviours and how they were verified with the CI job that runs each test, a Deviations section from the record, and a Changed tests section from the guard with each red change and its approval. Hand each PR to [d-pr-watch](../d-pr-watch/SKILL.md), then `unwatch_pull_request` it in this thread. Its PR thread takes the updates from then on, and every update that reaches this thread rereads the whole build.

Report the PR links, checks, verification results, council scores and remaining gaps in the thread where the work started.
