# Mode `repro`

1. **Input**: the bug ticket if there is one (data, steps, observed, expected), else the user's description. Use the
   spec / doc lines the bug refers to, or that you find on the feature, for the expected result. Ignore old mock ids
   and identifiers: rebuild fresh data with the same shape. If the description lacks the request body or the steps,
   read the code to find the endpoint's contract and build a realistic one; ask only if that is impossible.
2. Reproduce on the chosen environment (see [environments.md](environments.md); `local`: the base branch, then the PR head if
   `pr` is given; `remote`: as the tester did).
3. **Reproduced:** keep the evidence (command and output, screenshot, network call, DB row) and find the cause
   (file:line) when you can. Add a failing test that captures it (same rules as `find`, "Keep the tests").
4. **Not reproduced:** list what was tried and what may differ (data volume, shared mock, real downstream services,
   remote config, timing). Suggest the other environment, and never conclude "not a bug" on that ground alone.
