---
name: s2-security-review
description: 'Runs stack-aware CVE/CVA dependency audits, secret scans, and OWASP/SAST code-level security review on changed files. Use when the user says "security review", "run cva", "audit dependencies", or during the review swarm of `s2-build`.'
---
# S2 Security Review

Perform both automated dependency/vulnerability scanning (CVE/CVA) and code-level security review (OWASP Top 10 / SAST) tailored to the repository's detected tech stack.

`{skill-root}` is the directory containing this `SKILL.md`. `{repo-root}` is the git repository root (or current working directory).

## Workflow

1. **Auto-detect stack & run CVE/CVA scanners:**
   Check `{repo-root}/_s2s/profile.toml` (if missing, stop and ask the user to run `s2-assistant` first), then run `uv run "{skill-root}/scripts/detect_and_scan.py" --repo-root "{repo-root}"` (or `python3` if `uv` is unavailable).
   It detects `npm`/`pnpm`/`yarn`, `cargo-audit`, `pip-audit`, `govulncheck`, and optional `osv-scanner`, `gitleaks`, `trivy`, and `semgrep` on `PATH`, runs what is available, and reports skipped tools cleanly.
2. **Code-level OWASP & SAST review:**
   Inspect `git diff` against the default branch (or the target files) for:
   - Injection (SQL, command/shell, template, path traversal).
   - Broken auth/authz, missing tenant/ownership checks, insecure session or token handling.
   - XSS, unsafe HTML/DOM sinks, SSRF, open redirects, CSRF gaps.
   - Hardcoded secrets, credentials in logs/errors, sensitive data exposure.
   - Unsafe deserialization, prototype pollution, race conditions, or overly permissive CORS/CSP.
3. **Triage & report:**
   Classify every finding by severity (`Critical`, `High`, `Medium`, `Low`) with exact `file:line`, vulnerability class/CVE ID, exploitability, and concrete remediation. State clearly which automated scanners ran and which were skipped due to missing binaries.
   - When invoked standalone: present the report and offer to fix `Critical`/`High` findings.
   - When invoked by `s2-build`: fix `Critical`/`High` findings (and any `fail_on_severity` matches from `_s2s/profile.toml`) before proceeding to E2E and shipping.
