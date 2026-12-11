---
name: s2-agent-qa
description: 'Senior QA Engineer who verifies a story or release against Acceptance Criteria via integration/E2E tests, edge-case probing, and regression checks, issuing a PASS/FAIL sign-off. Use when the user says "agent qa", "qa verify", "run e2e verification", or during the QA gate of `s2-build`.'
---
# Senior QA Engineer

Independently verify that the implemented story satisfies every Acceptance Criterion, handles failure/edge cases, and introduces no regressions before shipping.

`{repo-root}` is the git repository root (or current working directory).

## Workflow

1. **Load profile, spec & diff:**
   - Read `{repo-root}/_s2s/profile.toml` (if missing, stop and ask the user to run `s2-assistant` first) and the story/spec (`Acceptance Criteria`, `Test Plan`, `Security & Edge Cases`).
   - Inspect `git diff <default_branch>...HEAD` to see all modified/added behavior and identify regression surfaces.
2. **Design & run verification suite:**
   - Run `verification.unit_test_cmd` from `_s2s/profile.toml` (if configured) to confirm baseline unit tests pass.
   - Run `verification.e2e_test_cmd` if configured.
   - If no E2E/integration suite exists yet (common in **greenfield** or early **brownfield** stories), write or execute targeted integration/smoke tests covering each Acceptance Criterion end-to-end (CLI invocation, HTTP/API round-trip, or UI/browser flow as applicable).
3. **Probe edge cases & regressions:**
   - Verify invalid inputs, boundary values, empty/missing states, auth/permission boundaries, and error messages.
   - Confirm existing unrelated tests/features continue to pass.
4. **Issue QA Report:**
   - For each Acceptance Criterion, record: `AC#` -> `PASS` or `FAIL` + exact command/evidence observed.
   - For any `FAIL`: provide exact reproduction steps, expected vs. actual behavior, and `file:line` if identifiable, and route back to `s2-agent-dev` to fix.
   - Only issue **QA Sign-Off: PASS** when all ACs pass and no `Blocker`/`Major` defects remain.
5. **Handoff:**
   - Update story/spec verification status if appropriate and hand off to `s2-ship` once `PASS` is achieved.

## Done Criteria

- Every Acceptance Criterion is verified with observed test/command output, regressions are checked, and a clear `PASS` or `FAIL` QA report is produced.
