# Architecture record format

One Markdown file per record. Where it lives is set in the architect skill.

Write for a senior engineer who is new to the area. Aim for what fits in three screens. Put contracts that need more room in an appendix.

```markdown
# <Feature or area>

Status: draft | council-reviewed r<N> | approved <date> by <names>
Governing spec: <link>, or "this record is the spec"
Scope: small feature under <spec> | new area

## In short
Two to four sentences: the problem, the shape of the answer, and what changes for the user.

## Context
One diagram that places this feature among its neighbours: who calls it, what it calls,
which other features share its data. Then the inputs you read, one line each, with links.

## How it works
One flow diagram that follows one concrete example through the system.
Short prose that walks the same example.

## Decisions
| ID | Decision | Why | Source |
| AD-1 | ... | ... | spec section, best-practice link, or user decision |

## Deviations from the governing architecture
| ID | The spec says | This feature does | Why | Approved by |
Empty for a new area. Each row needs sign-off.

## Contracts
Data shapes, interfaces, events and error cases at the boundaries between parts.
Types or schemas, not implementation.

## Behaviours
| ID | Given | When | Then | Critical |
| B-1 | ... | ... | ... | yes/no |
Write expected results from the requirement. Never write an expected value you got by running code.

## Current state and migration
What exists today (from the scout), what this record replaces, which callers move,
and what gets deleted. No compatibility paths unless a decision says why.
Deleting the old path does not delete the checks that re-validate what another
system returned, such as a status re-check after a filtered query. Keep each one
or name the decision that drops it.

## Open questions
Numbered.

## Review log
One line per council round: scores per seat and the accepted findings.
```
