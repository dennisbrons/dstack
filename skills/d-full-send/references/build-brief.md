# Build brief

```markdown
Read ~/.claude/skills/unslop/SKILL.md and apply it to everything you write.

Build PR <n> of <feature>. Base: <branch>. Your branch already starts with the lock commit <sha>.

## Source of truth
The architecture record at <path>. It outranks the existing code. When the code disagrees with
the record, change the code. When you believe the record is wrong, stop and report the evidence.
Do not work around it.

## Your part
<The PR's section of plan.md, copied in full.>

## Tests
- Make the locked tests pass without changing them: <locked test files>.
- Add any tests you need.
- Change an existing test only when the change cites a behaviour, a decision or a bug, and put
  `Test-change: <path> <ref> <reason>` in that commit's trailers. On a feature route, every such
  change goes to the developer.

## Rules
- Move every caller to the new shape and delete the old path in this PR. No shims, no old and new
  side by side, no code kept because it already exists.
- Follow the repo's AGENTS.md, CLAUDE.md and contributing rules.
- To pick up a newer base, rebase onto `origin/<base>` and push with `--force-with-lease`. Never merge the base in.
- Run the repo's build, tests, lint and type check before you hand back.
- Commit on the branch. Do not open a PR.

## Hand back
The branch, the head SHA, the checks you ran with their results, and anything in the record or
plan that did not hold.
```
