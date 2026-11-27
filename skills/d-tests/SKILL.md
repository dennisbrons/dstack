---
name: d-tests
description: "Write the critical tests for an approved architecture record before any code exists, have the developer check them, lock them, and check a branch's test changes against the lock and the existing tests. Use it for /d-tests, when d-full-send reaches the test step, when someone asks whether a branch changed or weakened tests, or whenever tests were edited, skipped or deleted in a change."
license: MIT
compatibility: "Needs git and the t3-code MCP server."
---

# d-tests

Read [the rules](../d-mode/references/rules.md) first.

Tests are the second safeguard after the architecture. They only protect behaviour when they come from the requirement and not from the code that satisfies it, and when nobody can quietly edit them to make a build pass. This skill has two parts: write and lock the critical tests, and guard test changes.

## Write and lock

1. Check that the record's Status line reads `approved`. If not, stop and say the record needs sign-off.
2. Write `<work folder>/test-author.brief.md`. It holds the record's Contracts and Behaviours sections, copied unchanged, the repo's test conventions, and nothing else: no diff, no branch name, no plan. A test author who sees the implementation tends to test what the code does instead of what it should do.
3. Start the test author with `delegate_task`, on a different model from the builder, and a different vendor when one is available. Its task:
   - Write one or more tests per critical behaviour, named after the behaviour id, such as `B-3: 500 matching rows give a file with 500 rows`.
   - Derive every expected value from the behaviour and the contract. Never compute an expected value by running code.
   - Test through the contract, so each test fails if the behaviour breaks and keeps passing if only internals change. Follow [test design](references/test-design.md).
4. Run the tests. Reject the set and send the gap back when a critical test passes before the build, or when a critical behaviour id appears in no test name. A test that passes now proves nothing about the change.
5. Run [d-council](../d-council/SKILL.md) in tests mode on the set.
6. Show the developer the critical tests, one line per test: the behaviour id, the input and the expected result. This is the second point where the developer decides, because a wrong expected value here is locked in for the whole build. Ask them to confirm or correct each one.
7. Commit the confirmed tests as the first commit on the build branch, with the trailer `Test-lock: feature`, `Test-lock: bug:<KEY>` or `Test-lock: redesign`. For redesign, add one `Test-lock-contracts: <AD-n> <test path glob>` trailer per approved decision that changes an existing test's contract.

## Guard test changes

Run the guard before every internal review and before a PR leaves draft. Follow [the guard procedure](references/guard.md). It lists every test line the branch removes or changes and every added skip, and sorts each one:

- A line in a locked test may not change on any route. A needed change means the record needs an amendment and a new lock, so go back to [d-architect](../d-architect/SKILL.md).
- Every other listed line needs a `Test-change: <path> <ref> <reason>` trailer on a commit after the lock. `<ref>` is a behaviour id, a decision id or `bug:<KEY>`.
- On the feature route, every listed line is red. Features may add tests. They may not change what existing tests expect.
- On the bug route, a line citing that route's bug is not red. A bug fix may change the test that encoded the bug.
- On the redesign route, a line covered by a `Test-lock-contracts` trailer is not red.

A red line goes to the developer with the old line, the new line and the reason. Treat a red line as a sign that something may be wrong with the change, and look for that before you ask. Once a human other than the PR author approves the PR, the red line may pass.
