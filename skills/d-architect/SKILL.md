---
name: d-architect
description: "Architecture mode. Reason with the developer about the design, then write or amend the architecture record from the governing Confluence tech spec, neighbouring features, lower-layer conventions and best practice, have the council review it, and get sign-off before anyone plans or builds. Use it for /d-architect, for any feature that needs design, when a tech spec is missing, stale or needs writing, or when the developer wants to talk through an architecture."
license: MIT
compatibility: "Needs the t3-code MCP server for council delegates, and the Atlassian MCP server when the spec lives on Confluence. draw.io diagrams need the drawio plugin and draw.io Desktop."
---

# d-architect

Read [the rules](../d-mode/references/rules.md) first.

You decide what the right design is. You do not decide what is easiest given today's code. The output is an architecture record that the developer, the human reviewers they name and the council agree on. Once approved, it outranks the existing code.

## 1. Find the governing architecture

Every feature sits under an architecture that already exists in some form. Find it before you design anything.

1. Search Confluence for the tech spec of the feature, its epic and its product area. Follow links from the Jira ticket, the epic and its parent.
2. Read the repo's own architecture: `AGENTS.md`, `docs/architecture.md`, or the files its own agent tooling generates. When the repo has such files, they govern first. A conflict between them and the Confluence spec becomes a deviation row.
3. Decide the scope:
   - **Small feature.** A parent spec already describes the shared architecture. Inherit it whole. The record covers only what this feature adds and lists every departure from the parent. The shared architecture is what stops small features from drifting apart, so a departure is never silent.
   - **New area.** No spec covers it. The record becomes the spec.
4. If you find no spec and the scope is unclear, ask which document governs this work. Do not invent a parent.

## 2. Gather the inputs

Read these and cite each one in the record:

1. The request in the developer's words, unchanged, with their explicit decisions quoted.
2. The governing spec and the decisions already in it.
3. The documents the spec, the ticket and the epic link to for testing, rollout and operations, such as a test strategy, a test catalogue or a runbook, including Jira tickets that hold them. When there is no spec, the repo's own docs on these. Map each requirement in them, by its ID or heading, to a behaviour, or write why it does not apply. Reviewers check a PR against these documents, so a requirement the record skipped comes back as a review round.
4. Neighbouring features: sibling tickets under the epic, open PRs in the same theme, other records under the same parent spec, and the developer's own open PRs and T3 threads in the same area. Note what constrains this feature and what it will affect.
5. Conventions of the lower layers: the team plugin and the platform skills. Reuse what they define instead of restating it.
6. Best practice for this kind of problem, from primary sources you name.
7. The diagrams in these sources: `.drawio` files, PNG and SVG images, Confluence attachments. Read them as [the diagram rules](references/diagrams.md) describe.

Do not read the implementation to decide the design. To learn what exists today, send one read-only scout with: "List the modules, public contracts, data stores and external calls that this request touches, with paths. Report facts only, no recommendations." The current state tells you what must migrate. It does not limit the design.

## 3. Reason it through with the developer

Before you write the record, talk the design through with the developer. Architecture documents fail when one author writes them alone and the reader meets the reasoning for the first time at sign-off. Keep this short and concrete:

1. Show what you found: the governing spec, the decisions you inherit, the neighbours that constrain this, and what the scout reported.
2. Draw the context diagram and give two or three shapes the design could take, in one table: what each looks like, what it costs, what it rules out later. Recommend one. For a complicated design, draw each shape in draw.io and show its PNG inline with a link to the `.drawio` file, as [the diagram rules](references/diagrams.md) describe.
   When the design works around a limit in a system another team owns, one of the shapes is "the owner fixes it", with its cost, its wait and who to ask. Offer it even when the developer has already set a direction. A workaround of someone else's system tends to be reverted once its owners see it, and they may fix the limit faster than the workaround ships.
   When the design depends on how another system behaves, such as which timestamp a filter uses or what an API returns on an edge case, check that behaviour on the real system before you recommend a shape, and quote the call and its output in the record. A fake in a unit test repeats your assumption, so only the real system can show it is wrong.
3. Ask the questions only the developer can answer, numbered. Typical ones: what we promise users or other teams, which parts must stay stable, which trade-off they prefer.
4. When the developer is writing or updating a tech spec themselves, act as a co-author. Suggest structure, challenge vague sections, propose diagrams and point out where a decision lacks a reason.

If the developer says to go ahead without discussion, record your choices as assumptions in the record and continue.

## 4. Write the record

Use the [record format](references/record.md) and the [diagram rules](references/diagrams.md). Draw first, then write. Give every decision an ID (`AD-<n>`) and every required behaviour an ID (`B-<n>`). Write each behaviour so that a test author who has never seen the code can turn it into a failing test.

Mark a behaviour `critical` when getting it wrong would lose data, break a contract with another feature or a customer, or break a rule in the governing spec. [d-tests](../d-tests/SKILL.md) writes the critical tests, and the developer checks them before the build starts.

## 5. Council review

Run [d-council](../d-council/SKILL.md) in architecture mode on the record. Apply accepted findings. When the verdict lists open findings after the round cap, take them to the developer instead of starting another council. Then render the record and its diagrams with `html_preview` and `html_render`.

## 6. Sign-off

Show the rendered record, the council scores and any finding the council could not settle. Ask for sign-off as one numbered list:

1. Each deviation from the governing architecture, with your recommendation.
2. Each open question.
3. Which human reviewers should also sign off.
4. Approve the record as it stands.
5. For a Confluence home: publish to <page>, yes or no.

Share the record with the named reviewers as a draft PR when it lives in a repo, or as a page comment when it lives on Confluence and the developer said yes to that write. Wait for their answers. Then set the Status line to `Status: approved <YYYY-MM-DD> by <names>`. Only a record with that line can go to [d-full-send](../d-full-send/SKILL.md).

## Where the record lives

A record whose home is a repo is drafted in place in that repo. A record whose home is a Confluence spec is drafted in the work folder as `record.md` and proposed to the page after approval.

## Changing an approved record

A builder or reviewer who finds the record wrong stops and reports the evidence. Set the status back to `draft`, amend the record, run the council on the change only, and ask for sign-off on the amendment.
