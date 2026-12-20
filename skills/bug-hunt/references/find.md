# Mode `find`

The source decides the flow. A run can combine sources (ticket + docs + code).

## Source `code` (no spec needed)

Static review of the code, then confirm what can be confirmed.

1. Pick the scope: what the user named, else the services or modules the user's cwd points to. Do not sweep the whole
   workspace without being asked.
2. Read the code looking for defects that do not need a spec to be wrong: bad or injectable SQL, N+1 queries, missing
   transaction or wrong boundary, off-by-one and wrong loop bounds, null / empty-collection handling, swallowed or
   over-broad exceptions, wrong status codes, blocking calls on a request thread, missing timeouts, race conditions,
   resource leaks, time zone and date parsing, money rounding, validation that accepts what it should reject.
3. For each candidate: file:line, why it is wrong, a concrete input that triggers it. Rank by impact.
4. **Confirm** the ones you can with a failing unit test (or a run on `local`). Confirmed → bug. Not confirmed →
   **suspicion**, listed separately with what would confirm it.

## Source `docs` (feature already there)

1. Collect the rules from the docs (wiki pages or the project's docs).
2. Write the scenarios in `.bug-hunt/<slug>/scenarios.md`: one row per testable rule: doc quote (page or file, section),
   input (data, event, screen action), expected result, how it is checked (API call, UI step, DB query, message, mock
   journal). A rule that is not written, or that two sources contradict, goes to a **Questions** list: do not guess.
3. Go to "Run the scenarios".

## Source `ticket` (new feature / story ticket, Git issue or Jira)

1. Read the ticket (AC are the first rules), then the linked wiki pages and docs as in `docs`.
2. Write the scenarios as above, one row per AC and per rule, including the error and update cases the spec describes.
3. Go to "Run the scenarios".

## Run the scenarios (`docs` and `ticket` sources)

1. **Build mocks that respect the spec** in `.bug-hunt/<KEY or slug>/mocks/`: payloads with the fields and values the
   spec describes, and the error responses it lists. Start from `.bug-hunt/mocks/`. A mock useful elsewhere goes to
   `.bug-hunt/mocks/`. Fresh identifiers for each run.
2. Start the environment (see [environments.md](environments.md)), register the mocks, create the data (events), then
   run each scenario. Check every place the spec describes: API response, UI screen, DB row, messages and their
   status, the requests received by the mocks (the payload sent to a downstream service is part of the result).
3. **A failing scenario is a bug.** With `pr`, rerun the same scenario on the base branch to say whether the PR introduced it
   or it already existed.

## Keep the tests

Tests that found a bug: write them in the repo that owns the behaviour (JUnit / Vitest / Playwright), on a local
branch `bug-hunt/<KEY or slug>`, never committed or pushed without the user's go. Say where they are.
