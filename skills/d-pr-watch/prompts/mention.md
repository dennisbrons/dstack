I was mentioned on {{url}} ("{{title}}" by {{author}}, branch `{{head_ref}}` into `{{base_ref}}`). Trigger: {{reasons}}. Newest mention: {{mention_stamp}}. PR watch last handled `{{previous_marker}}`.

Find out what the people who mentioned me want from me, and answer it as the rules at the end of this message allow.

1. {{>related-threads}}
2. Find the mentions: PR comments, inline comments and review bodies that name me or one of my teams (`gh pr view {{number}} --repo {{repo}} --comments`, `gh api repos/{{repo}}/pulls/{{number}}/comments`, `gh api repos/{{repo}}/pulls/{{number}}/reviews`). For each, quote it and state the question or request in one sentence.
3. Read only as much of the PR and its code as the questions need. Check out the head detached (`git fetch origin pull/{{number}}/head && git checkout --detach FETCH_HEAD`) if you need the code, or `gh repo clone {{repo}}` first in a scratch folder.
4. If a question depends on intent or requirements, read the context:
{{>jira-spec}}
5. Per mention: the question, the answer, and the evidence (code with `path:line`, ticket, spec). A factual question that the code or the spec answers is an act item. A question about what I want, prefer or promise is an ask item. A request for a full review is an ask item: say so and stop there.

{{>relevance}}

{{>autonomy}}

{{>closing}}
