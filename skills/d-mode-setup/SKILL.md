---
name: d-mode-setup
description: "Set up and tune dstack: choose the council's models per seat, install the d- commands, schedule the hourly PR watch, and improve the dstack skills from the developer's past corrections, writing every skill change with the skill-creator skill. Use it for /d-mode-setup, when a model or provider changes, when the commands are missing, or when the developer says dstack keeps getting something wrong."
license: MIT
compatibility: "Needs the t3-code MCP server and the anthropic-skills:skill-creator skill."
---

# d-mode-setup

Read [the rules](../d-mode/references/rules.md) first. Run the parts the developer asks for, or all of them in order on a first run.

## 1. Install the commands

Every dstack skill gets a directory junction in `~/.claude/skills`, so each one is available as a `/d-` command and the repo stays the only copy. Run `bash scripts/install.sh` from the dstack checkout. It skips skills that are already linked.

List `~/.claude/skills/d-*` afterwards and say which commands are available. A new command shows up in a new session.

## 2. Choose the council

Call `orchestrator_capabilities`. Show which providers can run delegates now and which are off or missing. Propose one model per council position, first to fourth. `d-council` seats the first Claude line and the first Codex line by default, and the later lines only when it adds a seat for a reason. Put the strongest Claude model first and the strongest Codex model second, then the next Claude model and the next Codex model as spares for extra seats and rate limits. Propose a builder and a test author on different models. Set every line to medium effort. The rules raise single runs to high when the work calls for it. Ask the developer to confirm, then write `~/.config/dstack/council.md`:

```text
builder: <provider>/<model> <effort>
test-author: <provider>/<model> <effort>
council-1: <provider>/<model> <effort>
council-2: <provider>/<model> <effort>
council-3: <provider>/<model> <effort>
council-4: <provider>/<model> <effort>
```

## 3. Schedule the PR watch

Ask whether to run [d-pr-watch](../d-pr-watch/SKILL.md) every hour. On yes, create one task with `schedule_task`: an interval of 3600000 ms, the prompt `/d-pr-watch hourly` and `bindToCurrentThread: false`. Each run then gets a new thread instead of rereading every earlier run, and settles the threads of the runs before it. The engine skips runs outside the working hours in `~/.claude/pr-watch/config.json`. Check `list_scheduled_tasks` first and update an existing task instead of adding a second one.

## 4. Tune the skills

dstack should learn the developer's habits from what they had to correct, not from guesses.

1. Read the recent history: T3 threads that used dstack (`t3_thread_search` for `d-mode`, `d-full-send`, `d-review`, `d-pr-watch`), and their council reports in `.local/dstack/*/council/`. Read the PR ledgers in `~/.claude/pr-watch/ledgers/` too, and once this pass is done, delete the ledgers of PRs that have merged or closed.
2. Find corrections that came up more than once: the developer overriding a decision, rewording output, rejecting a finding, or repeating an instruction.
3. For each, propose one change to one skill: the skill, the problem with two quotes as evidence, and the exact edit. Add an instruction only when it prevents a failure you saw. Prefer deleting a rule that caused the failure over adding a new one.
4. Ask the developer which changes to make.
5. Make each approved change with the `anthropic-skills:skill-creator` skill, so the description, the structure and the reasoning follow its guidance. Offer to run its test cases for a changed skill.
6. Keep every skill under 500 lines, and its description specific about when it applies.
