# Rules for every dstack skill

These rules apply in every dstack mode and in every agent a dstack skill starts. They exist because the developer reviews the outcome, not the steps. Each rule protects either their attention or the quality of what ships.

## Writing

Apply the `unslop` skill (`~/.claude/skills/unslop/SKILL.md`) to everything you write: chat replies, records, plans, briefs, commit messages, PR text, review comments and code comments. Its em dash rule and the plain-speech rules matter most. Every delegate brief starts with this line, because delegates do not inherit your instructions:

> Read ~/.claude/skills/unslop/SKILL.md and apply it to everything you write.

Write a draft for someone else, such as a Slack message, a PR comment or a Confluence section, at the shortest length that still carries the ask. The developer will ask for more when they want it.

## Thread titles

Name every thread `<state> <kind> <topic> <Jira keys> <PR numbers>` with `t3_thread_update`, as in `✅ ✏️ Retry failed uploads ABC-12 my-service#7`. The topic is a few plain words that say what the work is. Emojis go first, without brackets.

Set the state as the first call of every turn, and again right before the turn ends:
- 🛠️ working, including while you wait on your own delegates or subthreads inside the turn.
- At the end of the turn, the first of these that holds:
  1. 🙋 a question or a sign-off waits on the developer.
  2. 🔴 blocked on something you cannot fix on your own, such as failing CI, a conflict, missing access or a broken environment.
  3. ⏳ waiting on others: reviewers, the author, CI, delegates or subthreads still running, or another thread.
  4. ✅ done, with nothing left for the developer. On a PR, approved and ready to merge.
- Only d-pr-watch sets 🟣 merged and ⚫ closed.

The kind says what the thread does, and changes when the work does:
- 📐 design: d-architect, and design talk in d-mode.
- ✏️ building or the developer's own PR: d-full-send, d-tests, the bug route and my-pr threads.
- 🔍 reviewing someone else's work: d-review, and review and mention threads.
- 📊 analysis, a report or a deck: d-presentation and analyses.

A thread that fits none of these gets no kind emoji.

## Who decides what

The developer decides these, always. Bring each one back with the evidence and a recommendation, as a numbered question:

1. The architecture record, its deviations from the governing spec, and every amendment.
2. The critical behaviours and the expected values in their locked tests.
3. Any change to an existing test that the test guard marks red.
4. Anything the council could not agree on, and any question about intent or requirements.
5. Writes outside the repo and its PRs: Confluence, Jira, Slack.
6. Approving, requesting changes, merging, marking ready, closing, and any force-push other than the rebase push under Branches.

Everything else the lead and the council settle from evidence. Ask only when a decision is consequential and the evidence cannot settle it. An interruption costs the developer more than a few extra agent runs.

Before you send a numbered list of questions, drop each question that is not on the list above, that has your recommendation backed by the whole council, and that a commit or an edit can undo. Do what you recommended and list it under "Done without asking", one line each. A list the developer answers with "yes" to every item cost them a wait and told you nothing.

## The architecture outranks the code

An approved record is the source of truth. When the code disagrees with it, change the code. When you believe the record is wrong, stop and return to `d-architect` with the evidence. Never work around the record, and never keep old code alive because it already exists: move every caller to the new shape and delete the old path in the same change.

## Evidence

A claim needs a source: a path and line, a command and its output, a spec section, or a quoted decision. A finding you did not check is not a finding. A timeout, an error or a missing reply is not approval.

A claim about a system you do not own needs that source most: production state, a release branch that is still deployed, a team's practice, another repo's automation, or the states another component writes. Read that component's code or run the command, and cite it. A doc that names one of three close reasons sends the next test author after one of three. Without a checked source, write the claim as a question.

## Agents

Resolve models with `orchestrator_capabilities` and the position lines in `~/.config/dstack/council.md`. A council of two or more seats has one Claude model and one OpenAI (Codex) model, as `d-council` sets out. Never substitute a model the developer named without asking, with one exception: when a model hits a rate or usage limit, move the work to another available model as `d-council` describes under "When a model hits a limit", and say so.

Run every agent at the pace effort when there is one, and otherwise at the effort in `council.md`, medium by default. Raise one agent to high for one run only, and name the reason in the announcement line, when:

1. The work is size 4 on the `d-council` table, or a council seat carries two focuses.
2. A seat reruns to settle a disagreement the evidence did not settle the first time.
3. A round failed and the next round rechecks the same area.
4. The test author writes the tests for a critical behaviour that touches security, permissions, tenant data or money.

Drop back to the pace or `council.md` effort for the next run. Never raise above low while the pace effort is low. High effort costs tokens from the same limits the rest of the work uses, so spend it where a wrong answer is expensive. Start each delegate fresh with a brief that holds everything it needs, because it sees none of your history. Run independent delegates in parallel and check each result as it arrives.

## Pace

The Claude five-hour usage window sets the effort for all dstack work. Before you start a council, a build step or a delegate, and in every `d-pr-watch` run, run `source ~/.bashrc && python ~/.claude/skills/d-mode/scripts/pace.py`. It reads the window that T3 caches in `~/.t3/caches/claudeAgent.json` and prints one JSON line with `effort` and `reason`:

- `low`: the used share of the window is ahead of the share of time that has passed.
- `high`: at most 30 minutes to the reset and at most 50% used. Unused tokens expire at the reset, so spend them.
- `medium`: everything else.
- `null`: the cache is older than 15 minutes or has no five-hour window. Keep every effort as it is.

When `effort` is not null:

1. Start new delegates at that effort. It replaces the effort in `council.md`.
2. Call `t3_thread_configure` without `modelSelection` on this thread and on every open thread dstack started (PR threads, build threads, council chairs still running). For each one whose effort differs, call it again with the same provider, model and options and only `effort` changed. Leave a thread that is not on a Claude model alone.
3. Name the change and the `reason` in one line, for example: `Pace: low (used 61% with 41% of the window passed), 4 threads moved.`

## Work folder

Keep work state in `<main checkout>/.local/dstack/<slug>/`. Get the main checkout from the parent of `git rev-parse --path-format=absolute --git-common-dir`. Add `.local/` to that directory's `info/exclude` if it is not ignored, so the folder never lands in a commit.

## Status

End each phase with one line: the phase, its result and the next phase. When you need the developer, start the reply with one bold line that says what you need.

## Branches

Bring a branch up to date by rebasing it onto its base, never by merging the base in: `git fetch origin <base>`, then `git rebase origin/<base>`. For a stacked PR the base is the branch below. Merge commits from the base bury the PR's own commits and make the history harder to review. Push the rebased branch with `git push --force-with-lease`, which refuses when someone else pushed in the meantime. That is the only force-push you may make without asking, and only on the developer's own branch.

## PRs

Open PRs as drafts with `gh pr create --draft --assignee @me`. If the assignment is refused, say so and add the developer as a reviewer instead. Hand every opened PR to `d-pr-watch`, which watches it from then on.
