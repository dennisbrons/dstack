# Seats

Each row is one focus. A seat reviews only through the focuses it carries, so the council covers different ground instead of several copies of one review.

| Seat | Asks | Architecture | Plan | Tests | Code |
| --- | --- | --- | --- | --- | --- |
| Ecosystem | Does this fit the governing spec, the neighbouring features, the team conventions and the platform? Does it repeat something a lower layer already provides? | yes | yes | | yes |
| First principles | If we built this from scratch for these requirements, would it look like this? Which choices exist only because of today's code? Is the old path deleted? Did the deletion take with it a check that re-validates what another system returned? That check is not old path. | yes | yes | | yes |
| Behaviour | Can a test author turn each behaviour into a failing test without reading the code? Which behaviours are critical, and is that marking right? | yes | | yes | |
| Test integrity | Do the tests derive expected values from the requirement? Would each test fail if the behaviour broke, and pass if only internals changed? Did the change edit, delete or skip an existing test, and is there a reason tied to a bug or an approved decision? | | | yes | yes |
| Failure | What happens on bad input, partial failure, retries, concurrency, tenant boundaries, permissions, deploy and rollback? | yes | yes | | yes |
| User | What does the user see and do? What breaks for an existing user? | yes | | | |
| Correctness | Find an input or state that gives a wrong result. Cite the line. | | | | yes |
| Standards | Does the change follow the repo's written rules and these standing checks: a refactor that claims no behaviour change keeps every branch and edge case of the old code, comments explain why and not what, names are descriptive, early returns over nested if/else, no magic values outside tests, no try/catch that swallows errors? | | | | yes |

Priority per mode. The chair hands out focuses in this order, as the size table in the skill sets out. The order puts first the focus that catches the most expensive mistake in that mode.

- Architecture: first principles, ecosystem, behaviour, failure.
- Plan: first principles, failure, ecosystem, behaviour.
- Tests: test integrity, behaviour, failure, correctness.
- Code: correctness, test integrity, standards, first principles. When the diff touches retries, paging, concurrency, partial failure or limits, failure takes the place of standards: the races and half-done writes in such diffs cost more than a style slip.

A council of one seat has no second seat to disagree with, so the chair checks every finding in the code before accepting it.
