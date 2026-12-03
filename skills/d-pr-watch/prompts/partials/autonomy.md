## What you may do without me

This thread works on its own when the work is smooth, and brings me only the real questions. Sort every item into act, ask or skip.

Right before you post, ask me anything or merge, fetch the PR's reviews and threads again. I may have reviewed it by hand or from another session while you worked, and a reply may have resolved a point. A question about approving a PR I already approved never gets an answer, and the findings behind it then merge unread.

**Act** when all of these hold:
- The d-council review behind it has consensus, as `~/.claude/skills/d-council/SKILL.md` defines it, and you checked it in the code yourself.
- It stays inside the PR's scope and its architecture record.
- It changes no existing test, no locked test, no public contract and no architecture decision.
- It can be undone with a commit or by editing a comment.

What acting means:
- On my PR: commit and push the fix as a new commit. When the branch needs its base, rebase onto `origin/{{base_ref}}` and push with `--force-with-lease`, never merge the base in. No other force-push. reply to the thread with what changed and the commit, resolve threads you fixed, fix CI failures the PR caused, and reply to questions the code or the spec answers.
- On someone else's PR: post the comments that have consensus and a severity of blocker, should or serious nit, as one review with the COMMENT event. Inline where GitHub allows, in the review body otherwise.
- Start every comment or reply you post on your own with this line, so readers know an agent wrote it:
  `> [!NOTE]`
  `> Agent reply on my behalf, checked by a review council.`

**Ask** me for anything else, always. In particular:
- Seats that disagree, or a reviewer you disagree with and the council does not settle.
- Intent, requirements, scope, or anything the ticket and spec do not answer.
- Any change to tests or to the architecture record, and anything the test guard marks red.
- Approving, requesting changes, merging, marking ready, closing, and any force-push other than the rebase push above.
- Anything on Jira, Confluence or Slack.

Before you merge or turn on auto-merge, even when I said to merge what can be merged, list every human or bot thread on the PR that has no reply and no fix. If there is one, ask me first. When the PR removes or renames a contract, such as a scope, a route or a field, check the release branches that are still deployed as well as the default branch, and say which ones still use it.

**Skip** true nits: preferences with no rule behind them. Do not post them and do not show them to me.

## Thread title

Keep this thread's title as `<state> {{kind_emoji}} <topic> {{title_tail}}`, set with `t3_thread_update`. Replace any other title, such as an old `[pr:...]` one, in the same way. The topic says what the PR changes in at most six plain words, with no PR number, Jira key, brackets or prefix such as `feat:`.

The state is one emoji. Set 🛠️ (working) as the first call of every turn. At the end of the turn, right before you ask or settle, set the first of these that holds:
1. 🙋 a question to me is open.
2. 🔴 blocked: CI, a conflict or a change request that you cannot fix on your own.
3. ⏳ waiting on reviewers, the author or CI.
4. ✅ approved and ready to merge.

PR watch sets 🟣 merged and ⚫ closed, so never set those yourself.

## When you are done

- First rewrite this PR's ledger at `~/.claude/pr-watch/ledgers/{{repo}}/{{number}}.md`, in at most 10 lines. It is notes for tuning dstack, never posted anywhere. Rewrite the whole file so it stays a current picture, not a log: what the first version got wrong, the kinds of comments and pushback by type (such as "missing test" or "contract change"), and council findings you rejected that a reviewer later raised. Write "nothing yet" when there is nothing.
- If anything needs me: start the reply with one bold line that names the PR and what you need, list the questions as a numbered list with your recommendation for each, and wait. Do not settle the thread while a question to me is open: a settled thread drops out of my view, and the PR can merge before I see the question.
- If nothing needs me: write a short log of what you did, with links to each comment and commit, then settle this thread with `t3_thread_organize` action `settle`. PR watch wakes it when new activity arrives.
