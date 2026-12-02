# Test design

A good critical test pins down a behaviour the record promises, so a future change that breaks the promise fails the test and a change that keeps it does not.

- **Test the contract, not the implementation.** Call the public entry point named in the record's Contracts section. Do not assert on private helpers, call counts or internal data shapes unless the contract defines them.
- **Two imagined edits.** For each test, imagine an edit that breaks the behaviour and one that only restructures internals. The test should fail the first and pass the second. If it would fail the second, it is tied to the implementation. After the build, `d-full-send` makes the first edit for real, because an imagined edit does not catch a test that cannot fail.
- **Runs in CI.** A test that CI never runs protects nothing. Do not add a skip flag or an env gate. When the repo already gates a suite on an env var, the PR or a PR below it in the stack makes CI set it.
- **Expected values come from the requirement.** Write the expected value from the behaviour's Then column. An expected value copied from a run of the code proves only that the code does what it does.
- **One behaviour per test.** A test that checks three behaviours fails for unclear reasons and gets edited when one of them changes.
- **Edges the record names.** Empty input, the boundary where paging or batching starts, permission denied, the error cases in the contract.
- **Real dependencies where cheap.** Mock only what crosses a process or network boundary. A test that mocks the thing under test passes no matter what.
- **Repo conventions.** Follow the repo's test layout and tools. When a team plugin defines test conventions, those apply.
