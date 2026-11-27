## Find one reviewer to ask on Slack

{{url}} still needs approval, and nobody from {{teams}} has reviewed it yet. The request goes to a whole team, so nobody in particular feels it is theirs. Find one person I can message on Slack who is likely to review it soon.

PR watch ranked these team members by how fast they gave a first review on recent merged PRs in this repo:

{{candidates}}

1. Treat the ranking as a starting point. Check the top candidates and drop anyone who is a poor pick right now:
   - Map each GitHub login to a Slack user: `gh api users/<login> --jq '.name, .email'`, then `slack_search_users` with the name or email. Skip a candidate you cannot match with confidence, and say so.
   - Read their Slack profile with `slack_read_user_profile`. Drop anyone whose status says out of office, on leave or vacation, and note their time zone: someone whose working day is over is a worse pick than someone online now.
   - Prefer someone who knows the touched paths: `git log --format='%an' -- <paths>` on the default branch, or a CODEOWNERS entry naming them.
   - If no candidate fits, look for the team's channel or a team lead with `slack_search_channels` and suggest posting there instead.
2. Pick one person, and give a short reason tied to the evidence: response time, paths they know, status and time zone. Name a backup.
3. Draft the Slack message with the /unslop skill. Keep it to three or four sentences: the PR link, what it changes in one line, how big it is, why I am asking them in particular, and what kind of review I need. No pressure phrases, no "quick review" if it is not small.
4. Do not send anything. Ask me whether to send it with `slack_send_message`, save it as a Slack draft with `slack_send_message_draft`, or skip it.
