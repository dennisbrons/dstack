---
name: d-council
description: "Review an architecture record, a plan, critical tests or a code change with a council of agents. Each seat has its own focus and, where possible, a model from a different vendor, and the chair checks every finding against the evidence. Use it for /d-council, whenever another dstack skill asks for a council round, or when the developer asks for a second opinion, a multi-model review or a swarm."
license: MIT
compatibility: "Needs the t3-code MCP server."
---

# d-council

Read [the rules](../d-mode/references/rules.md) first.

You are the chair. You seat the members, brief them, check what they report and decide. You do not vote. Members on different vendors and with different focus areas catch different mistakes: one model follows a call through every caller, another notices that a requirement disappeared. That is why each seat gets one focus instead of the whole review.

## Start the chair

The session that calls the council does not chair it. Seat reports, the code read to verify findings and every later round would pile up in that session, and it needs the room for the build or the PR thread it runs. It starts the chair as one delegate and reads only the verdict:

1. Write `<work folder>/council/chair.brief.md` with the mode, the paths to the material (base and head SHAs for code), the size when the caller passed one, the key requirements, the developer decisions and settled findings quoted, and the work folder. Its first line is: "You are the d-council chair. Read ~/.claude/skills/d-council/SKILL.md and follow it from Seat the council. Start the seats with `delegate_task` as it says."
2. Start it with `delegate_task`, `isolation: "shared"`, `role: "review"`, on the strongest Claude model in the position lines, at the caller's effort. Wait for it. When the wait ends before the verdict arrives, follow the task's `next`.
3. Read `<work folder>/council/verdict.md`. Take its open questions to the developer. Open a seat report only when a verdict line is unclear.

The chair delegate skips this section. When it cannot start delegates, the first line of its verdict says so, and the caller runs the council itself from the next section.

## Seat the council

### Size it to the work

Seat between one and four members. Every member costs a full read of the material, and the token limits are shared with the build, so a cheap fix gets one reviewer and complex material gets four. Score the work on these signals and take the highest size any signal reaches:

| Size | Signal |
| --- | --- |
| 1 | Prose: a draft, a message, a page summary, research notes. Also a small diff in one area that changes no contract, no data shape and no test, and the existing tests cover it. Typo, config value, a fix with a clear reproduction. |
| 2 | A normal change in one area: new behaviour behind an existing contract, or a refactor that the locked tests pin down. |
| 3 | The change crosses areas or repos, changes a contract or data shape, or touches a critical behaviour. A record for a small feature under an existing spec. A diff of more than 1,000 changed lines, whatever it touches: on PRs of that size, human reviewers found many points a one- or two-seat council missed. |
| 4 | A new area, a migration, a multi-PR redesign, or anything touching security, permissions, tenant data or concurrency. A record that becomes a new spec. |

The developer's word overrides the score. When a caller passes a size, such as `d-full-send` from its plan, use it. Say the size and the signal that set it in the announcement line.

Later rounds may shrink: reseat only the seats that had accepted findings in the round before, plus one fresh seat when an edit touched an area no remaining seat covers.

### Pick the seats and models

Take the first N seats from the mode's priority list in [seats](references/seats.md). When the repo has its own agent reviewers, skip a seat whose focus one of them covers, take the next one, and read their results as one more report.

Resolve models with `orchestrator_capabilities` and the position lines in `~/.config/dstack/council.md`. Without that file, fill seats with Claude models first, strongest first: Opus, then Fable, then Sonnet. Give the third or fourth seat a Codex model when one is available, so a council of three or more has a second vendor's view. Never seat Haiku on a council. If a provider is unavailable, say so in one line and continue with what is.

Announce the size and its reason, the seats, models, effort and round cap in one line.

### When a model hits a limit

Rate and usage limits are shared across every session, so a busy day can leave one model or provider out for hours. Waiting for the reset stalls the whole build, and dropping the seat leaves its focus unreviewed. Move the seat instead:

1. A delegate fails with a rate limit, a usage or quota limit, an overloaded error or a 429. Mark that model limited for the rest of this council, and its provider too when the error names the account or the provider.
2. Rerun the seat with the same brief on the next model in the position lines that is not limited. Prefer a model no other seat in this round uses, so the seats keep different views. Then take any other available model from `orchestrator_capabilities` that is not limited, Claude first, then Codex. Never Haiku.
3. Say the swap in one line ("failure seat: Opus limited, moved to Sonnet") and record it in the review log, so the developer can tell which model reviewed what.
4. When every allowed model is limited, stop the round. Tell the developer which models are limited and when they reset, if the error says. Do not pass a round with a seat missing.

A limit is not a timeout. A seat that timed out or returned no score still counts as `no score`. A seat moved to another model after a limit gets its report from that model.

## Run a round

Before round 1, write `<work folder>/council/context.md` once for the whole council. It holds the key requirements, the developer decisions and settled findings quoted, the sections of the governing spec that apply quoted with their source, the neighbouring features and conventions with their paths, and for code the base and head SHAs and `git diff --stat`. Every seat needs this, and without the file each seat looks it up again on its own. Add each new ruling to its settled list between rounds.

Write one brief per seat from [the brief template](references/brief.md) into `<work folder>/council/r<N>-<seat>.brief.md`. Fill in the request's key requirements, at most five per seat, split across seats when there are more. Launch all seats at once with `delegate_task`, `isolation: "shared"`, `role: "review"` and the seat's model in `target`. Each member writes only its report.

While members run, check each report as it arrives. For every finding:

1. Verify it against the record, the spec or the code it cites. Reject what you cannot verify, with the reason.
2. Reject a finding that reopens a developer decision, and add it to the brief's settled list.
3. Accept the rest and write down the exact edit.
4. Treat a wording, naming or style finding whose meaning is already clear as polish, whatever severity the seat gave it. Text that a builder or test author could read as a different behaviour stays a finding. So does a false statement in a code comment, a README, an API description or the PR text, however small: readers act on it, and reviewers flag it.

Do not verify, debate or rerun seats over polish. A council round costs every seat a full read, and polish does not change what gets built. Collect the polish items across seats for the finish.

When two seats disagree and the evidence cannot settle it, keep both positions in two or three lines each and list the question in the verdict for the developer. Do not average them.

## Consensus

Other skills act on council consensus without asking the developer. A finding has consensus when every seat that covers its area agrees with it, or raises it independently, and you verified it. A finding raised by one seat and not contradicted by another has consensus only when you verified it in the code yourself. Anything else goes to the developer.

## Finish

Apply the accepted edits and append the round to the review log of the record or plan. Start another round with fresh members and a "since round N" section listing the edits and the rejected findings with reasons.

A later round reviews the changes since round N and what they touch, not the whole material again. Point its briefs at the edits, as a diff or as the changed sections quoted, and in code mode at `git diff <head reviewed in round N>..<new head>`. The rest passed round N. Rereading it costs every seat a full read to find what the last round already had the chance to find.

Stop when the round produced no accepted blocker or should. Scores show where each seat stands, but do not hold a round open on their own: fresh seats always find something to dock a point for. Polish never starts a round. Stop at four rounds regardless, in every mode, and report the open findings with the decision each one needs. A timeout or a report without a `Score:` line counts as `no score`, and that round cannot pass.

After the last round, hand the polish list to one agent, or apply it yourself when it is short, in a single pass with no council review. In code mode, return the polish list with the findings instead: `d-review` turns the items worth a maintainer's time into serious-nit comments.

Write `<work folder>/council/verdict.md` in at most 500 words, and end your reply with `VERDICT <path>`. It is the only part of the council the caller reads, so it holds, one line each:

- the size and its signal, the seats, models and any limit swaps
- each round's scores per seat
- each accepted finding: severity, path and line, whether it has consensus, the edit, and whether you applied it
- each open question for the developer, with the positions and your recommendation
- the polish list, or what the polish pass changed
