# Guard procedure

Until the guard is a script, run these steps by hand. Each step reads only what is committed on the branch, so the answer is the same locally and in CI, and after a rebase.

1. Find the base: the PR base or the branch's upstream, then `git merge-base <base> HEAD`. Comparing against the merge base keeps changes that landed on main after the branch point out of the list.
2. Find the lock: `git log --format='%H %(trailers:key=Test-lock,valueonly)' <merge-base>..HEAD` and take the commit with a `Test-lock` trailer. No lock means stop: the build did not start from locked tests. Read the route from the trailer.
3. Find the test files from the repo's conventions: its test config, `AGENTS.md`, or the plugin's testing reference. If you cannot tell which files are tests, stop and ask.
4. Locked tests are the test files the lock commit adds or changes. List their changes with `git diff <lock>..HEAD -- <locked files>`. Any removed or changed line fails, whatever the route.
5. Existing tests are test files that exist at the merge base. List their changes with `git diff <merge-base>...HEAD -- <existing test files>`, excluding what the lock commit itself changed. Every removed line, and every added line that skips or focuses a test (`.skip(`, `.only(`, `.todo(`, `skipIf(`, `xit(`, `xtest(`, `xdescribe(`, `fit(`, `fdescribe(`, `@Ignore`, `@Disabled`, `[Fact(Skip`, `pytest.mark.skip`, `t.Skip(`), counts as a change.
6. Read the trailers: `git log --format='%(trailers:key=Test-change,valueonly)' <lock>..HEAD`. Match each listed change to a trailer for its path. A ref matches as a whole token, so `AD-1` does not match `AD-12`.
7. Report one line per change: path, locked or existing, removed, changed or skip, the ref or `missing`, red or not. Then the verdict: pass, or the changes that block it.
