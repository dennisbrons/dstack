# dstack

Agent skills for feature work in which the architecture is agreed first, critical tests are locked before any code exists, and the approved architecture outranks the existing code. The design is in [docs/architecture.md](docs/architecture.md).

## Commands

| Command | What it does |
| --- | --- |
| [/d-mode](skills/d-mode/SKILL.md) | Routes a request to the right mode. Start here. |
| [/d-architect](skills/d-architect/SKILL.md) | Talks the design through with you, writes the architecture record from the governing tech spec and the neighbouring features, has the council review it, and asks for sign-off. |
| [/d-council](skills/d-council/SKILL.md) | Reviews a record, plan, tests or diff with one Claude seat and one OpenAI seat by default, each with its own focus areas, in at most two rounds. |
| [/d-tests](skills/d-tests/SKILL.md) | Writes the critical tests from the record, has you confirm them, locks them, and guards later test changes. |
| [/d-full-send](skills/d-full-send/SKILL.md) | Plans and builds an approved record, verifies it, and returns draft PRs. Also runs bug fixes. |
| [/d-review](skills/d-review/SKILL.md) | Reviews a branch or PR against its record, key requirements and neighbouring work, grouped by theme. |
| [/d-pr-watch](skills/d-pr-watch/SKILL.md) | Watches your PRs and review requests, one reused thread per PR, acts where the council agrees and brings you the real questions. |
| [/d-presentation](skills/d-presentation/SKILL.md) | Builds a short HTML slide deck on a topic you name, with hand-drawn diagrams and a source behind every number. Given an architecture record, it builds the deck for its sign-off meeting. |
| [/d-mode-setup](skills/d-mode-setup/SKILL.md) | Chooses council models, installs the commands, schedules the hourly PR watch and tunes the skills with skill-creator. |

## Install

Run `/d-mode-setup`, or `bash scripts/install.sh` to link the skills into `~/.claude/skills`.

## Checks

```bash
uv run --group dev pytest
uv run --group dev ruff check .
uv run --group dev mypy skills/d-pr-watch/scripts/pr_watch.py skills/d-presentation/scripts/check_deck.py tests
```

The deck tests in `tests/test_check_deck.py` run the template in headless Chrome or Edge, and skip when neither is installed.

## Credits

dstack borrows ideas, not files, from [bstack](https://github.com/0xr3ngar/bstack), [tstack](https://github.com/t3dotgg/tstack), [pstack](https://github.com/cursor/plugins/tree/main/pstack) and [rstack](https://github.com/ruudandriessen/rstack). The PR watch engine started as the developer's own `pr-watch`. `d-presentation` is the one fork: its deck engine comes from bstack's `presentation` skill, as [the notices](THIRD_PARTY_NOTICES.md) set out.
