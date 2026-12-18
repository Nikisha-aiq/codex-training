---
name: codex-skill
description: Reproduce a reported software bug, capture it with a failing regression test, apply a focused fix, and rerun the tests. Use for test-driven bug fixes in this CodexLab repository.
---

# Test-Driven Bug Fixing

Follow the reproduce, red, green sequence for each requested bug. Preserve unrelated edits and stay within the requested scope.

## 1. Reproduce

Read applicable repository instructions and inspect the relevant implementation and existing tests. Identify the triggering input, expected behavior, and actual behavior. Run the smallest reliable reproduction against the current code before modifying it.

Use isolated fixtures, temporary storage, or a test database for operations that write data. Do not reproduce destructive behavior against live user records. For APIs, exercise the route through the existing test client or an isolated local server.

If reproduction fails, investigate input, environment, and version differences. Report a concrete blocker if it cannot be resolved; do not invent a failure or apply a speculative fix.

## 2. Red: Write and Run the Regression Test

Use the repository's test framework and conventions. If none exists, choose a minimal suitable runner and document its command. Avoid adding dependencies when existing tools suffice.

Assert the intended observable result, not the buggy behavior or implementation text. For an API, check response contents as well as status codes: HTTP 200 can still contain incorrect results. For persistence bugs, verify the state with a subsequent independent read.

Run the new test against unchanged application code. Confirm that it fails because of the reported bug, not missing dependencies, invalid fixtures, or setup errors. Record the command and expected-versus-actual failure. If it passes, refine the reproduction before changing production code. Add relevant boundary and unaffected-behavior cases where useful.

## 3. Green: Fix and Rerun

Apply the smallest maintainable correction that satisfies the behavior under test. Honor a user-selected fix when it is valid. Do not weaken assertions, skip failing tests, or mock the faulty logic to make the suite pass.

Rerun the same regression tests, then the relevant existing suite. Investigate new failures; distinguish pre-existing unrelated failures using evidence. Stop expanding scope once the requested behavior and affected checks pass.

Ensure verification uses the updated code; an existing server may still run an older version. Stop temporary servers created for testing. Keep the regression tests in the repository and document their runner if newly introduced.

## Report

Summarize the root cause, files changed, failing test result before the fix, passing result afterward, and exact rerun command. State any remaining failures or unverified behavior. Do not claim success when execution was blocked. Creating a commit, pushing, or deploying is outside this workflow unless requested.

## CodexLab Commands and Boundaries

Read `AGENTS.md` at the repository root. API routes are in `app/main.py`, validation in `app/schemas.py`, business logic in `app/service.py`, and JSON storage in `app/store.py`.

Use the existing standard-library unittest suite under `tests/`. From the repository root, run:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

Follow the existing isolated HTTP server and fixture patterns. For persistence tests, redirect `app.store.DATA_FILE` to temporary storage and use real reads and writes. Preserve `data/tasks.json` and unrelated working-tree changes. This skill applies only to this project.
