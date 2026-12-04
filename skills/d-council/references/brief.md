# Council brief

```markdown
Read ~/.claude/skills/unslop/SKILL.md and apply it to everything you write.

You are a seat on a review council, carrying the <focus> focus (or <focus> and <focus>). Round <N>. Mode: <architecture | plan | tests | code>.

Work alone and read only. Do not edit any file except your report. Do not post anything,
push, or move the checkout. Read-only git is fine.

## What you review
<Paths to the record, plan, tests or diff range. For code, the base and head SHAs and
`git diff <base>...<head>`. For a refactor, `git show <base>:<path>` for the old version.
In round 2, only the changes since round 1, with the full paths for citations.>

In round 2, review the changes listed here and what they touch. The rest passed the
round before.

## Context
Read <work folder>/council/context.md first. It holds the spec sections, conventions and
decisions you need. Do not search for them again. Open a source it cites only to check a finding.

## Key requirements
<At most five, numbered. Say for each one whether it holds.>

## Your focus
<Each focus's question from seats.md, copied in full.> Give each focus a full pass. Stay inside
them. Another seat covers the rest.

## Not open for debate
<Developer decisions, quoted. Findings already settled, each with the ruling.>

## Since round 1
<Edits applied and findings rejected, with reasons. Omit in round 1.>

## Scoring
Score 0 to 10 for your focus only. 10 means you found nothing a builder or user would trip over.
A finding is a blocker (the intended case is wrong) or a should (a real bug callers will hit,
a broken written rule, or text a builder or test author would read as a different behaviour).
Only findings lower the score, and each needs a citation: a path and line, a spec section, or a
contradiction between two quoted statements. Give the exact edit for each.

Spend your read on findings. Wording, phrasing, naming, formatting and style are not findings
when the meaning is clear, because one agent can fix them in a single pass and the code review
catches the rest. Put at most five of them under Polish, one line each with the edit, and only
when a maintainer would pay for leaving them. Leave out pure preference.

## Report
Write <report path>, at most 600 words. The first line is `Score: <integer 0-10>`. Then a
one-sentence verdict, numbered findings with severity, evidence and edit, and the Polish list.
End your reply with REPORT <report path>.
```
