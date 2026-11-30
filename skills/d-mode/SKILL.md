---
name: d-mode
description: "Start dstack work here. Routes a feature, bug, architecture question, PR review, PR watch or presentation request to the right dstack mode, with the architecture agreed first and critical tests locked before any code. Use it whenever the developer types /d-mode, asks to build or redesign a feature, fix a bug properly, review a PR, or set up dstack, even if they do not name dstack."
license: MIT
compatibility: "Needs T3 Code with the t3-code MCP server, git and an authenticated GitHub CLI. Confluence and Jira through the Atlassian MCP server."
---

# d-mode

Read [the rules](references/rules.md) first and apply them in every route.

## Pick the route

Start the reply with `Route: <route>. <one-sentence reason>`. When two routes fit, pick the lighter one and say what would move it up.

| Route | When | Skill |
| --- | --- | --- |
| Architecture | The developer wants to think through or write down a design, or a tech spec is missing or stale | [d-architect](../d-architect/SKILL.md) |
| Feature | New behaviour, or a change that needs design | [d-architect](../d-architect/SKILL.md), then [d-full-send](../d-full-send/SKILL.md) |
| Bug | Something behaves against its approved record or spec | [d-full-send](../d-full-send/SKILL.md), bug route |
| Tests | Write or check the critical tests for an approved record, or check a branch's test changes | [d-tests](../d-tests/SKILL.md) |
| Review | Review a branch or a PR, the developer's own or someone else's | [d-review](../d-review/SKILL.md) |
| PR watch | Check open PRs for feedback, failing checks or review requests | [d-pr-watch](../d-pr-watch/SKILL.md) |
| Presentation | A deck or slides on a topic the developer names, such as a record for its sign-off meeting | [d-presentation](../d-presentation/SKILL.md) |
| Setup | Choose council models, tune the skills, install the commands | [d-mode-setup](../d-mode-setup/SKILL.md) |
| Question | Explain code, a decision or a spec | Answer directly from the code, the history and the spec |

A feature always passes through the architect first, because the architecture is what keeps the implementation honest. A small feature under an existing spec still gets a short record that lists what it adds and where it departs from the spec.

## Running a route

Read only the selected skill and follow it. Announce a later change of route. A feature request authorizes the architecture work, the plan, the tests, the build and draft PRs, with the stops that the rules give to the developer.

On "stop" or "pause", cancel every delegate you started with `task_cancel`, tell every thread you started to stop, and report the state.
