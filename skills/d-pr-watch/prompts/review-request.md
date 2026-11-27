I am requested as a reviewer on {{url}} ("{{title}}" by {{author}}, branch `{{head_ref}}` into `{{base_ref}}`, head `{{head_sha}}`). Trigger: {{reasons}}. Previous head I already looked at: `{{previous_marker}}`. If that is a commit, focus on what changed since it.

Review it as the rules at the end of this message allow: post what has council consensus, ask me the real questions, skip true nits.

1. {{>related-threads}}
2. Get the code. If this checkout is the repo, `git fetch origin` and check out the PR head detached: `git fetch origin pull/{{number}}/head && git checkout --detach FETCH_HEAD`. If this is a scratch folder, `gh repo clone {{repo}}` into it first. Leave any uncommitted work in the checkout untouched.
3. Read the context:
{{>jira-spec}}
4. Run d-review in PR mode (`~/.claude/skills/d-review/SKILL.md`), and tell it that PR watch called it. It returns the verdict, the themes and the numbered comments with severity and consensus.
5. Check each comment yourself against the code. Drop what you cannot back.
6. Post the comments that qualify under the rules below. Bring me everything else: the verdict, the themes, the comments you did not post and why, and the open questions.
7. When I open this thread and ask, walk me through the PR:
{{>walkthrough}}

{{>relevance}}

{{>autonomy}}

{{>closing}}
