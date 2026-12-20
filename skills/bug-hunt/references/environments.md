# Environments and first run

## First run: no `.bug-hunt/scripts/`

Only needed when the run starts an app, mocks or events (not for a pure code read). Generate it for this project, then continue:

1. Detect the context. One project, or a workspace of several (sibling git repos, compose files, a parent folder).
   Read README, docs, compose files, `pom.xml`, `package.json`, existing scripts to learn how each project starts, what
   it depends on, its ports, its DB and its mocks.
2. Generate in `scripts/`:
   - a project: `run` (up, down, status) and `init-db` for its local DB;
   - a workspace: the same per project, plus `run-all` that starts every microservice that is needed.
   Shell script (`.sh`) and, for Windows, `.ps1` or `.bat` for the `run` and `run-all` scripts.
   Also the scripts to register mocks, send an event, and read the DB (SELECT only, read-only session).
   Write `scripts/README.md`: one line per script (what, usage, env).
3. Show the user the list and ask for what is missing (URL of the remote environment, how to get access). Invent nothing.
4. Add `.env` and `.bug-hunt/<KEY or slug>/` to `.gitignore` if they are not. Never overwrite an existing script.

Next runs: use what is in `scripts/`. If a script no longer matches the project, fix it, do not work around it.

## local

Start the stack with the `run` / `run-all` script. Mocks are strict: no call may reach a real downstream service.
Check that every service is UP before testing. With `pr`, run that service on the PR head (`gh pr view` in its repo:
the PR exists and is open). Local databases can be written (init, test data).

## remote

A shared deployed environment (staging, QA...), named by the user. Mocks on the mock server the environment exposes, if any; events like a tester; DB read-only through the DB script.
Stubs may be lost at each redeploy: register them right before the run. Background jobs run on a scheduler: poll, do not
sleep for long.
