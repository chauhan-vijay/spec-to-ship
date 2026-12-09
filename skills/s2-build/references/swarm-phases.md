# Swarm Execution Details

## Parallel Review Swarm

When the host harness provides subagents/workers, run these two reviewers concurrently on the branch diff (`git diff <default_branch>...HEAD`) against the generated spec:

1. **Code Reviewer (`s2-code-review`):** Reviews the dev diff against the generated spec (`<story>-spec.md` or inline spec) across spec/AC compliance, correctness, error handling, maintainability, and test quality. Returns concrete `file:line` findings classified as `Blocker`, `Major`, or `Minor`.
2. **Security Reviewer (`s2-security-review`):** Runs stack-auto-detected CVE/CVA scanners (`detect_and_scan.py`) plus OWASP/SAST diff inspection. Returns `Critical`, `High`, `Medium`, `Low` findings.

If the host harness does not support subagents, run `s2-code-review` first and `s2-security-review` immediately after in the same session.

## Fix & Re-verify Loop

- Address every `Blocker` / `Major` code finding and every `Critical` / `High` (or `>= security.fail_on_severity`) security finding.
- Re-run `unit_test_cmd` and any affected security check after fixes so no regression ships.
- Hand off to `s2-agent-qa` for final Acceptance Criteria and E2E verification before `s2-ship`.
- Document any waived `Low`/`Medium` findings in the PR body under `Security & Risk Notes`.
