PR watch found new activity on {{url}} again (`{{previous_marker}}` before, `{{marker}}` now). This thread has had {{rounds}} reconcile rounds, which is the limit.

Do not reconcile yet. Instead:

1. Summarize where this PR stands in five lines or fewer: what I approved, what is done, what is still open, and what the new activity is (`gh pr view {{number}} --repo {{repo}} --comments`, read only).
2. Ask me whether to continue, and suggest one option, for example "reconcile once more", "hand this back to the original thread", or "stop, I will handle it by hand".
3. If I say continue, first run `source ~/.bashrc && python ~/.claude/skills/d-pr-watch/scripts/pr_watch.py reset-rounds --key "{{key}}"`, then reconcile as the earlier reconcile messages in this thread describe.

{{>title}}

Start your reply with one bold line saying this PR hit the round limit and needs a decision. Do not send desktop or push notifications. Use the unslop skill for everything you write.
