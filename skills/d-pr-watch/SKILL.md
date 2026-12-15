---
name: d-pr-watch
description: "Watch my open PRs, PRs that request my review, PRs I reviewed without approving and PRs that mention me. Keep one T3 thread per PR, reused across runs, that reviews with the d-council, acts on its own where the council agrees, asks me only the real questions, and settles when nothing needs me. Run /d-pr-watch for a full run, /d-pr-watch hourly from the schedule, or /d-pr-watch brief for a read-only overview by theme. Use it whenever the developer asks what is waiting on them in GitHub, which PRs need attention, or to check reviews and CI."
license: MIT
compatibility: "Needs T3 Code with the t3-code MCP server, Python 3.13, and an authenticated GitHub CLI."
---

# d-pr-watch

Read [the rules](../d-mode/references/rules.md) first.

The engine is `scripts/pr_watch.py` next to this file. It keeps its state and config in `~/.claude/pr-watch/`, so runs remember which activity was already handled. Below, `ENGINE` means `source ~/.bashrc && python ~/.claude/skills/d-pr-watch/scripts/pr_watch.py`.

Always start from GitHub, never from the thread list. The engine asks `gh` for the open PRs I authored, the open PRs that request my review, the open PRs I reviewed without approving and the open PRs that mention me. Only those PRs are in scope. Look up threads one PR at a time, for the PRs the engine returned. A thread whose PR is not in that list is old work: leave it alone.

The goal is that a smooth PR needs nothing from me. Each PR's thread reviews, answers and fixes what the council agrees on, settles itself, and wakes up when there is new activity. Only real questions reach me. The prompts in `prompts/` hold the per-PR rules, and `prompts/partials/autonomy.md` sets what a thread may do on its own.

## Models

- Lookups run on `claude-haiku-5-5` at low effort: reading the poll output, finding each PR's thread, listing threads and reading PR state for the brief. Run them through `delegate_task` on that model when this thread runs on another model. Keep them here when this thread already runs on Haiku.
- Every council for a PR review gives its Claude seat to `claude-sonnet-5-5` at low effort, in place of the first Claude line in `~/.config/dstack/council.md`. The other seats are filled as `d-council` sets out.
- Haiku never takes a council seat. This skill sets low effort for the seats it runs, in place of the effort in `council.md`.
- Run the pace check from the rules at the start of every run, before the poll, and apply it to the PR threads. A pace of medium or high moves the PR threads but leaves the lookups and council seats above at low.

## Brief mode

When the argument contains "brief", do only this section and stop. It opens no threads and changes no PR state.

1. Run `ENGINE poll --peek`. On `{"skipped": ...}` reply "PR watch skipped: <reason>." and stop.
2. Group the `digest` rows by theme: rows that share a Jira key in `jira`, or whose titles name the same feature. Name each theme in a few words and add the Jira key. Put rows that fit no theme under "Other".
3. Order the themes that hold at least one of my PRs first, then review-only themes. Within each block, rows with `needs_action` first, then the longest wait.
4. Read each PR's state with one call per PR: `gh pr view <url> --json isDraft,mergeable,mergeStateStatus,reviewDecision,statusCheckRollup,latestReviews,reviewRequests,body,updatedAt,baseRefName,headRefName`. Ignore bot reviews. Within a theme, sort the PRs in merge order: a PR whose base is another's head goes after it, fixes for something broken now go first, drafts last.
5. A row's thread is its `thread_link`. For a row without one, call `t3_thread_search` with `query: <row url>` and `limit: 5`, and take a match whose title or linked PR is that PR. Do not list all threads.
6. Write the brief: a bold first line with how many PRs need me, how many are mine and the oldest wait. Per theme a `###` heading starting with `[mine]`, `[review]` or `[mine + review]`, one sentence on the theme, then one numbered line per PR with its link, mine or review, the wait when it needs me, and its thread link. Under each, one bullet on what it does and one on its state, starting with a bold label: **Ready to merge**, **Needs rebase**, **Needs branch update**, **Changes requested**, **Waiting on review**, **Settled, nothing needed** or **Draft**.
7. When `include_team_requests` is false in the config, end with one line saying that PRs which request only a team are left out, and that setting it to true brings them in.
8. Keep it short. No tables.

## Full run

The argument "hourly" means the scheduled run. Without it, this is a run I started by hand. You are the dispatcher: you route work to the PR threads and do none of the PR work yourself.

### 1. Poll

The hourly run starts in a new thread each hour, so it never rereads earlier runs. First rename this thread to `PR watch hourly <YYYY-MM-DD HH:MM>` with `t3_thread_update`, so the next run can find it.

Run `ENGINE poll --hourly` for the hourly run, or `ENGINE poll` otherwise. On `{"skipped": "<reason>"}` reply "PR watch skipped: <reason>.", settle this thread with `t3_thread_organize` and stop. Otherwise you get `{"items": [...], "gone": [...], "digest": [...]}`. If `items` and `gone` are both empty, skip to step 6.

Each item has a `kind`:

- `my-pr`: a PR I opened got feedback, failing CI or needs a reviewer.
- `review-request`: a PR requests my review, or got a new head since my thread last looked.
- `reviewed`: a PR I reviewed, where my latest review is not an approval, and someone else pushed or commented after that review. The engine finds these with a `reviewed-by:@me` search on every poll, so a review I submitted from another session or by hand counts too. A PR with nothing new since my review stays in the digest and starts no thread. The item carries the review-request thread when there was one. A PR that still requests my review gets a `reviewed` item too when someone replies or reviews after my review, because GitHub often keeps or re-adds the request and the `review-request` kind only wakes on a new head. Its pushes stay with `review-request`, and when both would fire in one poll only the `review-request` item comes.

### 2. Find each PR's thread

1. Call `t3_project_list` once. An item's project has `repositoryIdentity.displayName` equal to `item.repo`, ignoring case.
2. Call `t3_thread_list` with `allProjects: true`, `includeSubagents: false`, `limit: 100`, and page until `nextCursor` is null. Ignore this thread.
3. The item's **PR thread** is `item.thread_id` when that thread still exists, settled or not. Settled threads are reused, because they hold the history of every decision on that PR. Otherwise look for a thread whose `pullRequests[].url` equals `item.url`, then `t3_thread_search` with `query: item.head_ref`. An archived thread cannot take messages: treat the item as having no PR thread, and pass the archived thread as a related thread.
4. Other threads linked to the same PR are **related threads**. List them with `link`, title, `threadId` and status.
5. When the lookup found a PR thread that is not `item.thread_id`, record it with `ENGINE link --key "<item.key>" --url "<item.url>" --thread-id "<thread id>" --thread-link "<thread link>"`. Do this for every item, also one you leave unrouted, so the digest shows the thread and step 5 closes it out when the PR goes away.

### 3. Start PR guides

Collect the `review-request` items that have a project and either no PR thread or the reason "new head". If there are any, call `write_pull_request_guides` once with their URLs and do not wait. Guides are optional: the PR threads work without them. If the call fails, for example because guides are off or no project in this environment is a checkout of the repo, retry once without the PRs the error names, then note the failure in one report line and carry on with step 4.

### 4. Route each item

- **A PR thread exists.** If it is settled, call `t3_thread_organize` with `unsettle` first. Then compact it before it acts, so a long-lived PR thread does not drag every earlier round into the new one: `t3_thread_send` it `/compact Keep the PR's open items, every decision I made, what you posted and what you are waiting on. Drop tool output.` with `mode: "queue"`. Then `t3_thread_send` it `PR watch: read <item.reconcile_file> in full and follow it.`, plus the related threads it has not seen, also with `mode: "queue"`, so it lands after the compaction. Skip the compaction for a thread that is running, because it is mid-task. When several items share one PR thread, compact it once and send one message that lists every item's reconcile file, to be handled in one pass with one council round.
- **No PR thread.** Call `t3_thread_launch` with `title: item.thread_title`, `runtimeMode: "full-access"` and the message `Read <item.prompt_file> in full and follow it. It is your task for this thread.` plus the related threads. With a project, first run `git -C <project workspace root> fetch origin <item.base_ref>`, because a stacked PR's base is a feature branch the checkout may never have fetched, and the launch fails on a ref that does not resolve. Then pass `projectId` and `workspaceStrategy: {type: "worktree", baseRef: "origin/" + item.base_ref}`. Without one, pass `scratch: true`.

After the send or launch succeeds, record it: `ENGINE ack --key "<item.key>" --marker "<item.marker>" --url "<item.url>" --thread-id "<thread id>" --thread-link "<thread link>"`.

### 5. Close out gone PRs

A gone PR was merged or closed, or my review request was answered. It is old work, so never send its thread a message: that would wake a finished thread for nothing. For each `gone` entry, run `ENGINE forget --key "<gone.key>"`. A thread can carry more than one PR: check every PR in its `pullRequests` with `gh pr view <url> --json state`, because the state T3 shows can be stale. If any of them is still open, leave the thread's title and settled state alone; the last PR to go closes it out. Otherwise, if the PR merged or closed (`gh pr view <gone.url> --json state`), replace the emoji at the start of its thread's title with 🟣 for merged or ⚫ for closed, using `t3_thread_update`. Renaming does not wake the thread. Then, if the thread is idle and not settled, settle it with `t3_thread_organize`, unless its last message asks me a question: leave that thread open and list it in the report as "merged with a question to you open". Leave a running thread alone, because it may be finishing work I approved, and leave alone a thread this run just routed an item to. A `review-request` goes gone once I submit a review, and its thread often gets the `reviewed` item in the same run.

### 6. Workstream threads

The report goes to one fresh thread per workstream, not to this thread. Saving tokens matters more than prose here.

The workstreams are `workstreams` in `~/.claude/pr-watch/config.json`, a list of `{"name", "hint"}`. Without it, use:

- `DRI rotation`: reviews and mentions that reach me because I am on call or the rotation reviewer.
- `Inner loop`: my own feature work and the reviews that belong to it.
- `Dependency track`: hard dependency upgrades inside the service itself, such as a framework or ORM major version.

1. **Notes.** Each workstream keeps `~/.claude/pr-watch/notes/<workstream slug>.md`: one line per PR, at most 20 words, of the form `<url> | <state> | <what I am waiting on>`, plus at most 5 lines of standing notes at the top. The notes file is the only memory a workstream thread has.
2. **Assign.** Give every `digest` row and every routed item to one workstream. A PR already listed in a notes file stays there. Decide the rest from the title, repo, Jira key, author and the hints. Put a PR you cannot place in `Inner loop`. Do this here, in one pass, not in the workstream threads.
3. **Clear the old ones.** The threads of the last run are in `~/.claude/pr-watch/workstream-threads.json`, as `{"<workstream>": "<thread id>"}`. Look them up by id, because the threads rename themselves, and archive each one with `t3_thread_organize`, so every run starts clean. Leave a thread alone whose last message asks me a question, and pass its link to the new thread for that workstream.
4. **Launch.** For each workstream with at least one row, routed item or open question, call `t3_thread_launch` with `title: "PR watch · <workstream> <YYYY-MM-DD HH:MM>"`, `scratch: true`, `runtimeMode: "full-access"` and `modelSelection: {instanceId: "claudeAgent", model: "claude-sonnet-5-5", options: [{id: "effort", value: "low"}]}`. First write its rows to `~/.claude/pr-watch/runs/<YYYY-MM-DD-HHMM>/<workstream slug>.json`, each row trimmed to `url`, `title`, `kind`, `status`, `waited_days`, `needs_action`, its thread link and `routed_now`. Its message names the workstream, its hint, that file and the gone PRs among its rows, then this task:

   > Read ~/.claude/skills/unslop/SKILL.md and apply it to everything you write. Read `<notes file>`. Read `<rows file>`. Do not open the PRs or call GitHub: everything you need is in the rows and the notes. Write the report: a bold first line with how many PRs need me and the oldest wait, one line per routed PR with its link, what happened and its thread link, then "Waiting on you" from the rows where `needs_action` is true, longest wait first, with one next step on each row that waited more than three working days. Say nothing about PRs with no change and no wait. Then rewrite the notes file: drop gone PRs, update the rest, keep the limits. Then settle this thread with `t3_thread_organize`, unless you listed something waiting on me.

   After the launches, overwrite `workstream-threads.json` with this run's threads, keeping the entry of a thread you left open for a question.
5. **This thread.** Reply with one line per workstream thread, its `link` verbatim, and settle this thread. For the hourly run, also settle the earlier `PR watch hourly` threads except this one.

When no workstream has anything to say, launch nothing and reply with one line.
