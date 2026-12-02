## What you may do without me

This thread works on its own when the work is smooth, and brings me only the real questions. Sort every item into act, ask or skip.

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

**Skip** true nits: preferences with no rule behind them. Do not post them and do not show them to me.

## When you are done

- If anything needs me: start the reply with one bold line that names the PR and what you need, list the questions as a numbered list with your recommendation for each, and wait.
- If nothing needs me: write a short log of what you did, with links to each comment and commit, then settle this thread with `t3_thread_organize` action `settle`. PR watch wakes it when new activity arrives.
