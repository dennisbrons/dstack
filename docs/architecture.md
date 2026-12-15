# dstack

Status: draft
Governing spec: the team's agent harness model, which puts each agent rule in one of four layers: personal, repo, team and platform. dstack is the personal layer.
Scope: new area. This record is the spec for dstack.

## In short

dstack is a set of agent skills for one developer. It runs work in a fixed order. The architecture is agreed first. Critical tests are then written from the architecture, and only after that does anyone write code. A builder treats the approved architecture as more important than the existing code. Locked tests never change during a build. A test that existed before the change may only be edited for a reason that cites a bug or an approved decision, and a script checks this. Councils of agents with different focus areas, on models from different vendors where available, review each step. The developer and the human reviewers they name sign off on the architecture. A human other than the PR author approves any test change the guard marks red. The council and the lead handle everything else.

## Context

```mermaid
flowchart LR
  dev[Developer] -->|request| dstack
  subgraph personal[Personal layer]
    dstack
    prwatch[pr-watch]
  end
  subgraph inputs[Read by the architect]
    spec[Confluence tech spec]
    jira[Jira epic and siblings]
    prs[Open PRs in the theme]
  end
  subgraph repo[Repo layer]
    agents[AGENTS.md and architecture docs]
    repotools[Repo reviewers and evals]
  end
  subgraph shared[Team and platform]
    plugin[Team plugin]
    platform[Platform skills]
  end
  spec --> dstack
  jira --> dstack
  prs --> dstack
  agents --> dstack
  plugin -->|conventions, test globs| dstack
  platform -->|product how-to| dstack
  repotools -->|results on the branch| dstack
  dstack -->|draft PRs| gh[GitHub]
  dstack -->|proposed spec edits| spec
  gh -->|feedback, CI| prwatch
  prwatch -->|review requests| dstack
```

Inputs read for this record:

- The developer's requests in the dstack planning conversation of 2026-11-23, summarised as numbered user decisions in the work folder's `request.md`.
- The team's agent harness model: the four layers, the open question of where the workflow lives when the repo's own reviewers and the personal layer both review, and the rule to put each rule in the lowest layer where it is true for everyone.
- [bstack](https://github.com/0xr3ngar/bstack): one lead per feature, a work folder shared by all worktrees, council rounds with scores, settled user decisions, and redesign from first principles.
- [tstack](https://github.com/t3dotgg/tstack): "timeout, error, or no reply is not approval".
- [pstack in cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack): tests that derive expected values from the requirement, and a second agent's sign-off before a check is loosened.
- The developer's own skills `do-work`, `pr-review` and `pr-watch` in `~/.claude/skills`. `pr-review` contributes at most five expectations per reviewer, a fixed list of standing checks, findings as a numbered comment list, and no posting without approval. `pr-watch` contributes theme grouping of PRs.

## How it works

The example: "Add CSV export of all rows that match the current filters" in an app that already has a shared table architecture.

```mermaid
sequenceDiagram
  participant D as Developer
  participant L as Lead
  participant A as Architect
  participant C as Council
  participant T as Test author
  participant B as Builder
  D->>L: request
  L->>A: architecture mode
  A->>A: find spec, neighbours, conventions
  A->>C: record draft
  C-->>A: findings per seat
  A->>D: record, deviations, questions
  D-->>L: sign-off, with named reviewers
  L->>L: detailed plan
  L->>T: behaviours and contracts only
  T-->>L: failing tests, lock commit
  L->>B: plan and lock
  B-->>L: branch, tests green
  L->>L: test guard, repo checks
  L->>C: code review
  C-->>L: findings
  L->>D: draft PR, proof, open items
```

The architect finds the tech spec for the app's tables and works out that this is a small feature under it. The scout reports that the table loads 50 rows a page. The record decides that the export runs the same filter query without paging. It names "500 matching rows give a file with 500 rows" as a critical behaviour. The council's behaviour seat asks what happens with zero matching rows, which becomes a second behaviour. The developer and a named reviewer sign off. A test author on a different model writes both tests against the export contract, each named after its behaviour id. The lead confirms that both fail, and the test author commits them as the lock commit. The builder makes them pass without touching them. The test guard confirms that no locked or existing test line changed, and the repo's own checks run on the branch. The code council reviews the diff with those results, and the lead opens a draft PR. From then on, `pr-watch` watches it.

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> draft: council round with accepted findings
  draft --> council_reviewed: council round passes
  council_reviewed --> approved: developer and named reviewers sign off
  approved --> draft: amendment
  approved --> [*]: published to its home
```

## Decisions

| ID | Decision | Why | Source |
| --- | --- | --- | --- |
| AD-1 | A feature runs in five modes, always in this order: architect, plan, critical tests, build, review. A later mode never starts without the output of the one before it. | The developer wants architecture agreed before code, and tests that are not shaped by the implementation. | User decisions 1, 11 |
| AD-2 | The architecture record is the source of truth. A builder who finds it wrong stops and sends evidence back to the architect. The builder does not work around the record. An amendment returns the record to draft. | "The architecture is more important than the pre-existing code." | User decision 2 |
| AD-3 | The architect reads specs, neighbouring features, the conventions of the lower layers and best practice. It does not read the implementation. A read-only scout reports the current state as facts, and the record treats that state as something to migrate, not a constraint. | This keeps the design from fitting itself to today's code. | User decisions 3, 4 |
| AD-4 | Each record finds its governing architecture first: a Confluence tech spec, the repo's architecture docs, or a shared parent spec for small features. A small feature inherits the parent, and every deviation from it is a row that needs sign-off. | "Smaller features will have a shared architecture, which safeguards deviating decisions." | User decision 9 |
| AD-5 | Planning has two levels. The architecture record answers what and why. The developer approves it, together with the human reviewers they name: through a draft PR for a repo record, or a page comment for a Confluence spec, posted only after the developer says yes. Their answers go in the Status line. The detailed plan answers how and in which PRs. It needs no approval unless it contradicts the record. | The developer asked for a two-pronged plan, and for the architecture to be agreed by the developer, human reviewers and agents. | User decisions 1, 6 |
| AD-6 | The test author writes the critical tests from the record's behaviours and contracts before the builder starts. The test author is never the builder's agent. Its brief holds the behaviours and contracts and no diff or plan. Each test names the behaviour id it covers. The lead runs the tests and rejects the lock commit if a critical test passes, or if a critical behaviour has no test. Where two vendors are available, the test author and the builder run on different vendors. | A test written by the agent that writes the code tends to repeat that code. | User decision 5, pstack |
| AD-7 | The test guard is a script that compares the branch with its merge base. It lists every test line the branch removes or changes, and every line it adds that skips or focuses a test. Locked tests may not change on any route. A change there means the record needs an amendment and a new lock. Every other listed line needs a commit trailer that cites a behaviour, a decision or a bug. The route decides what is red. On the feature route every listed line is red. On the bug route, a line citing that route's bug is not red. On the redesign route, a line is not red if it cites an approved decision that names the changed test's contract. A red line passes only when a human other than the PR author approves the PR. The guard reads only what is committed on the branch or recorded on the PR, so it gives the same answer locally and in CI, and after a rebase. | "Tests being altered should be a red flag." Agents commit as the developer, so a trailer cannot prove who approved. A PR review from another account can. | User decisions 4, 5, pstack countersign rule |
| AD-8 | Councils use fixed focus areas. The chair sizes each council by the work: one seat for a cheap fix, and otherwise two seats, one Claude and one OpenAI (Codex) model, each carrying one focus or, for larger work, two at high effort. The chair adds a third or fourth seat only for a written reason: the developer asks, two seats disagree and the evidence does not settle it, or round 1 shows a size 4 area no seat covers. A council runs at most two rounds per invocation, and round 2 rechecks only the edits that changed behaviour, a contract or a test. `d-full-send` sizes once per PR and passes the size to every council in that build. The calling session starts the chair as one delegate and reads only its verdict, so seat reports and verification reads stay out of the build and PR threads. The chair writes one shared context file per council, and rounds after the first review only the changes since the round before. The chair checks every finding against the evidence. When two seats disagree and the evidence cannot settle it, the chair takes both positions to the developer instead of averaging them. A timeout or missing score is `no score`, and that round cannot pass. | The developer asked for a council with different focus areas and a size that matches the work so token limits last, and then for fewer, higher-quality rounds on one Claude and one OpenAI model. | User decisions 7, 19 |
| AD-9 | PR review and PR watching are part of dstack. `d-review` reviews any branch or PR with the code council, against its record, its key requirements (at most five per seat) and the neighbouring work in the same theme, and groups findings by theme. `d-pr-watch` takes over `pr-watch`: the same engine and state, one T3 thread per PR reused across runs, and an hourly run within working hours. A PR thread acts on its own where the council has consensus: on the developer's PRs it fixes, pushes, replies and resolves; on other people's PRs it posts blocker, should and serious-nit comments as a COMMENT review. It skips true nits, brings every real question to the developer, marks itself unread when it needs them and settles itself when it does not. It never approves, requests changes, merges or force-pushes. Every comment it posts on its own says an agent wrote it. `d-review` and `d-full-send` replace `pr-review` and `do-work`. | The developer wants smooth PRs handled without them and real questions always brought back. | User decisions 8, 16 |
| AD-10 | Work state lives in `<main checkout>/.local/dstack/<slug>/`, which the lead adds to the common git directory's `info/exclude`. A record whose home is a repo is drafted in place in that repo. A record whose home is a Confluence spec is drafted in the work folder and proposed to the page after approval. | Every worktree sees the work folder, and an approved architecture belongs to the repo or the spec, not to one developer. | bstack, harness layers |
| AD-11 | Rules that hold for everyone start in dstack and move down a layer once proven. The test guard moves to the team plugin as a hook and a CI check. dstack ships no test file globs or skip patterns. The guard reads them from the repo, or from the plugin's conventions, and refuses to run without them. | The harness model puts each rule in the lowest layer where it is true for everyone. Which files are tests is a repo fact. | Harness model |
| AD-12 | dstack does not track bstack. It keeps no upstream remote, and copies ideas, not files. The one exception is the deck engine of `d-presentation` (AD-20), forked once at a pinned commit and credited in `THIRD_PARTY_NOTICES.md`. | The developer does not want to merge upstream. | User decisions 10, 20 |
| AD-13 | In a repo with its own agent tooling (architecture docs, reviewers, evals), the repo layer goes first. The architect reads the repo's architecture docs as governing input next to the Confluence spec, and a conflict between them is a deviation row. The council seats no member for a focus that a repo reviewer covers. The lead runs the repo's reviewers and evals on the branch before the code council, and gives their results to the chair as one more report. If the repo already guards test edits, dstack uses that guard. | The harness model asks where the workflow lives when two review loops exist. | Harness model |
| AD-14 | Every dstack command starts with `d-`: `d-mode` routes, and `d-mode-setup`, `d-architect`, `d-council`, `d-tests`, `d-full-send`, `d-review`, `d-pr-watch` and `d-presentation` can also be called directly. The prefix keeps them apart from other stacks' `council` and `architect`. `d-mode-setup` installs them as directory junctions in `~/.claude/skills`, so the repo stays the only copy. Once dstack is on GitHub, `npx skills add <repo>` works too. | The developer asked for `d-` commands. | User decision 13 |
| AD-15 | A bug fix runs under the approved record of the feature it breaks, and skips the architect mode. Its first commit is a lock commit with a failing test that reproduces the bug. If the fix changes a behaviour in the record, the bug becomes an amendment and the architect mode runs. | Bug fixes need no new architecture, and the developer's rules allow them to change tests. | User decision 5 |
| AD-16 | The developer confirms the critical tests before the build starts: one line per test with the behaviour id, the input and the expected result. | A wrong expected value in a locked test holds for the whole build. Architecture and critical tests are the two places the developer checks. | User decision 15 |
| AD-17 | `d-mode-setup` chooses the council models, installs the commands, schedules the hourly PR watch, and tunes the skills from repeated corrections. It makes every skill change through the skill-creator skill. | Skills written to one standard trigger reliably and stay readable. | User decision 14 |
| AD-18 | The architect talks the design through with the developer before it writes the record: what it found, two or three shapes with a recommendation, and the questions only the developer can answer. It co-writes when the developer writes a tech spec. | Architecture documents fail when the reader meets the reasoning for the first time at sign-off. | User decision 17 |
| AD-19 | Every skill and every delegate brief applies the unslop skill to all prose. | The developer reads and ships this text. | User decision 18 |
| AD-20 | `d-presentation` builds short HTML decks, only on a topic the developer names. Given an architecture record, it builds the deck for the sign-off meeting. With no topic, it asks for one and builds no recap of the developer's own work. It writes `facts.md` with a source for every number before it draws, checks the layout with a script in a headless browser, and has a fresh agent on another vendor check the facts of a deck others will see. Requests for a `.pptx` or a deck in the company's branding go to the PowerPoint skills with the same facts. The deck engine is forked from bstack. | Of the four stacks, only bstack has a presentation skill, so the developer asked to fork it where the others give no evidence. bstack's default two-week recap of the developer's PRs is left out, because the developer wants decks only on topics they name. pstack's `ketchup-video` adds the slide plan and the one-picture rule, and `principle-explain-the-number` the source behind each number. | User decision 20, bstack, pstack |
| AD-21 | The Claude five-hour usage window sets the effort of all dstack work. `skills/d-mode/scripts/pace.py` reads it from the T3 cache: low when usage runs ahead of the time passed, high when the reset is at most 30 minutes away with at most half used, and medium otherwise. dstack applies it to new delegates and, through `t3_thread_configure`, to its open threads. A cache older than 15 minutes changes nothing. | The developer asked for low effort across the board when spending runs ahead of the refresh, medium again once it is back on pace, and high when the reset is close with plenty left. Only the session window counts. | Developer, 2026-12-15 |

## Deviations from the governing architecture

| ID | The spec says | dstack does | Why | Approved by |
| --- | --- | --- | --- | --- |
| D-1 | The personal layer is bstack, "a shared default with personal tuning on top". | dstack is a separate stack that copies ideas and tracks no upstream. | User decision 10 | Developer, pending sign-off |

## Contracts

```text
Work folder  .local/dstack/<slug>/
  request.md            the request unchanged, numbered user decisions, key requirements
  record.md             draft record when its home is a Confluence spec
  plan.md               detailed plan: PR table, files per PR, behaviours per PR
  test-author.brief.md  the record's Contracts and Behaviours sections, copied unchanged
  council/              r<N>-<seat>.brief.md, r<N>-<seat>.md
                        chair.brief.md, context.md, verdict.md

Record approval
  the record's Status line reads: Status: approved <YYYY-MM-DD> by <names>

Lock commit, the first commit of a build branch
  trailer  Test-lock: feature | bug:<JIRA KEY> | redesign
  trailer  Test-lock-contracts: <AD-n> <test path glob>    one per approved decision
                                                           that changes a test contract
  The guard finds the lock by its trailer, so a rebase does not lose it.

Test change trailer, on any commit after the lock
  Test-change: <path> <ref> <reason>
    <ref>  B-<n>, AD-<n> or bug:<JIRA KEY>, matched as whole tokens

Test guard  test-guard [--base <ref>]
  base      defaults to the upstream branch; the diff is merge-base to HEAD
  reads     test globs and skip patterns from the repo's test guard config
  prints    one line per listed test line: path, kind (locked or existing),
            change (removed, changed or skip), ref or missing, red or not
  exit 0    nothing listed, or nothing in a locked test, every line has a ref,
            and every red line is covered by a human approval on the PR
  exit 1    any other listed line
  exit 2    no lock commit, no config, or a config that matches no file
  Line-level rules (numbering, rename handling, skip patterns per language) are
  set in the plan for build step 2 and pinned by its tests.

Council seat config  ~/.config/dstack/council.md
  <seat>: <provider>/<model> <effort>
Council report
  first line: Score: <integer 0-10>
```

## Behaviours

Behaviours of the test guard script get unit tests in build step 2. Behaviours of the skills get eval scenarios: a fixture work folder and an expected outcome, run by the behaviour seat at the end of the PR that adds the skill.

| ID | Given | When | Then | Critical |
| --- | --- | --- | --- | --- |
| B-1 | A record whose Status line is not approved | the plan or build mode starts | it stops with "the record needs sign-off" and writes nothing | yes |
| B-2 | A locked test | the branch changes or removes a line in it, on any route and with any trailer | the guard exits 1 | yes |
| B-3 | A branch that only adds test files, or adds lines to existing tests without skips | the guard runs | it exits 0 and lists nothing | yes |
| B-4 | The feature route and a changed line in an existing test with a valid trailer | the guard runs | it lists the line as red and exits 1 until a human other than the PR author approves the PR | yes |
| B-5 | The bug route for `bug:X-1` and a changed existing test line whose trailer cites `bug:X-1` | the guard runs | it lists the line as not red and exits 0 | yes |
| B-6 | The bug route for `bug:X-1` and a trailer that cites `bug:X-2` | the guard runs | it lists the line as red | yes |
| B-7 | The redesign route and a changed line in a test that a `Test-lock-contracts` line covers | the guard runs | it lists the line as not red and exits 0 | yes |
| B-8 | An existing test, not locked | the branch removes a line with no trailer, on any route | the guard exits 1 | yes |
| B-9 | An existing test | the branch adds a line that skips or focuses a test | the guard lists it as a skip and treats it as a change | yes |
| B-10 | A test line added to main after the branch point | the guard runs on the branch | it does not list that line | yes |
| B-11 | A branch rebased onto a newer main | the guard runs | it finds the same lock and gives the same result as before the rebase | yes |
| B-12 | No lock commit on the branch, or no test guard config | the guard runs | it exits 2 | yes |
| B-13 | The test author's brief | the lead writes it | it contains the Contracts and Behaviours sections unchanged and no diff, branch name or plan | yes |
| B-14 | A lock commit where a critical test passes before the build, or a critical behaviour id appears in no test name | the lead checks the lock | it rejects the lock and sends the gap back to the test author | yes |
| B-15 | A council member that times out or returns no `Score:` line | the chair closes the round | the review log records `no score` and the round does not pass | no |
| B-16 | A builder who finds the record wrong | it reports | the build stops, the record returns to draft, and the architect runs on the amendment | yes |
| B-17 | A review of any PR | it finishes | dstack has made no GitHub write except a draft PR the lead opened, until the developer approves specific comments | yes |
| B-18 | A small feature under a parent spec | the architect writes the record | each departure from the parent appears as a deviation row awaiting sign-off | yes |
| B-19 | An approved record whose home is Confluence | sign-off ends | the page and its comments change only after the developer answered yes to the publish question | yes |

## Current state and migration

Version 1 exists, written ahead of sign-off on the developer's instruction. All nine skills are in `skills/`: `d-mode`, `d-mode-setup`, `d-architect`, `d-council`, `d-tests`, `d-full-send`, `d-review`, `d-pr-watch` and `d-presentation`. Shared rules are in `skills/d-mode/references/rules.md`. `d-pr-watch` carries the `pr-watch` engine, with an hourly mode and tests, and keeps using the state in `~/.claude/pr-watch/`. The bstack files that this repo started from were deleted, and their history went with them.

What is still missing:

1. The test guard as a script. `d-tests` describes the procedure as steps for now. The script, with unit tests for B-2 to B-12, comes next.
2. Eval scenarios for the skill behaviours (B-1, B-13 to B-19), built with the skill-creator test cases.
3. Retiring the old `pr-watch`, `pr-review` and `do-work` skills once `d-pr-watch` has run for a week.

## Open questions

1. Should the test author wait for a second vendor when only one is available, or is a fresh agent on the same vendor enough? Rounds 1 and 2 ran on Claude models only, because Codex is not installed and the Cursor and Grok providers are off.
2. Should a plan that adds or splits PRs in a way the record did not foresee go back to the developer?

## Review log

- r1: ecosystem 6 (Fable 5.2), first principles 5 (Opus 5.5), behaviour 4 (Sonnet 5.5). Accepted 16 findings. The guard reads commit trailers, defines routes, skips, line numbers and ids, and has four more behaviours. Human reviewers sign off. Repo tooling goes first in repos that have it. D-1 logs the bstack deviation. `state.md` and unused inputs are gone. No finding was rejected.
- r2: ecosystem 6 (Opus 5.5), first principles 6 (Sonnet 5.5), behaviour 5 (Fable 5.2). Accepted 16 findings. Chair ruling: the record states the guard's rules as behaviours and leaves line-level diff mechanics to the plan for build step 2, where its tests pin them. The lock is now a trailer-marked commit that survives a rebase and cannot change on any route. Red lines need a PR approval from a human other than the author, because trailers cannot prove who approved. The diff runs from the merge base. dstack ships no test globs. Repo reviewers run on the branch before the code council. Skills are renamed `dstack-<mode>` and are not user-invocable. Bug fixes run under the existing record (AD-15). A standards seat covers `pr-review`'s standing checks. No finding was rejected.
- Amendment by the developer, 2026-11-23: `d-` commands (AD-14), PR watch folded in with autonomy on council consensus (AD-9), developer check of critical tests (AD-16), setup through skill-creator (AD-17), the architect reasons with the developer (AD-18), unslop everywhere (AD-19). Open question 2 is settled. Not yet reviewed by the council.
- Amendment by the developer, 2026-11-23: councils size from one to four by the work, and seats fill with Claude models first (AD-8). Not yet reviewed by the council.
- Amendment by the developer, 2026-11-30: `d-presentation` (AD-20), with its deck engine forked from bstack as the one exception to AD-12. Not yet reviewed by the council.
- Amendment by the developer, 2026-12-04: the chair runs as a delegate that returns only a verdict, the council shares one context file, and later rounds review only the changes (AD-8). Not yet reviewed by the council.
- Amendment by the developer, 2026-12-04: councils default to one Claude and one OpenAI seat, add seats only for a written reason, and run at most two rounds per invocation (AD-8). Not yet reviewed by the council.
- Amendment by the developer, 2026-12-15: the five-hour usage pace sets the effort of all dstack work and its open threads (AD-21). Not yet reviewed by the council.
