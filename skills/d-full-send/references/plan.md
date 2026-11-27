# Plan format

```markdown
# Plan: <feature>

Record: <path or link>, approved <date>
Route: feature | bug:<KEY> | redesign

Council size for the plan: <1-4>, because <signal>

## PRs
| PR | Base | Delivers | Files | Est. lines (code / tests) | Council size and signal |
| 1 | main | B-1, B-2, AD-1 | ... | ... | 3, changes the export contract |

## Per PR
### PR <n>
- What changes, per file, in pseudocode for each changed function.
- Callers that move to the new shape, and the old path that gets deleted.
- Critical behaviours and their locked tests.
- How to verify each behaviour on the real system: the exact command, request or UI steps.

## Contradictions with the record
None, or each one with the evidence. Any entry stops the build until the developer decides.

## Review log
```

Estimate line counts by measuring a comparable merged change in the same repo with `git diff --shortstat`.
