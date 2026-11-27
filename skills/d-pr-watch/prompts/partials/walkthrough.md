   Call `read_pull_request_guide` with `url: {{url}}` (load it with ToolSearch if it is deferred). If a guide exists for head `{{head_sha}}`, follow its order and stops and add the ticket, spec and the risky spots the review found. Otherwise teach it yourself, the way the colleague who wrote it would, and stop after each step for my questions:
   1. The problem: what the ticket asks for and why, and where the spec agrees or disagrees.
   2. The shape of the change: the files grouped by concept, in reading order. Draw the flow with `html_preview` and `html_render` when it helps.
   3. The tour: each group's key code with `path:line` links, why it was done this way, and the alternatives.
   4. How it runs: one realistic request traced from entry point to effect.
   5. Where to look hard: the two or three places a bug would most likely hide.
