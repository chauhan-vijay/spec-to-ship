---
name: s2-code-review
description: 'Spec-driven code review workflow skill that takes the dev diff and reviews it against the generated story spec, acceptance criteria, and engineering quality standards. Use when the user says "code review", "review diff against spec", "review this branch", or during the review swarm of `s2-build`.'
---
# Code Review

Review a developer diff against its generated story spec (`<story>-spec.md` or inline spec) and engineering quality standards. Produces actionable `file:line` findings classified by severity (`Blocker`, `Major`, `Minor`), independent of IDE or external frameworks.

`{repo-root}` is the git repository root (or current working directory).

## Inputs

1. **Dev diff:** Determine the diff to review:
   - On a feature branch: `git diff <default_branch>...HEAD` (plus any uncommitted changes via `git diff` if reviewing pre-commit).
   - On the default branch or when specified: `git diff --staged` or `git diff`, or the commit range provided by the user.
2. **Generated spec & story:** Locate the corresponding spec (`<story>-spec.md` or story in `_s2s-output/` / `stories.locations`), `_s2s-docs/project-context.md` (if present), any guidelines in `_s2s-docs/guidelines/` (if present), and `{repo-root}/_s2s/profile.toml` (if missing, stop and ask the user to run `s2-assistant` first). If no spec path was provided, infer from the branch name (`{story_id}-{slug}`) or modified files in `_s2s-output/`, or ask once if ambiguous.

## Review Lenses

Evaluate every changed file in the diff across these five lenses:

1. **Spec & Acceptance Criteria Compliance:**
   - Is every Acceptance Criterion and `Decisions Resolved` item from the spec implemented accurately?
   - Are there missing edge cases, unimplemented requirements, or out-of-scope changes (scope creep)?
2. **Correctness & Edge Cases:**
   - Logic bugs, off-by-one errors, null/empty/boundary handling, concurrency/race conditions, state leaks, and backward compatibility.
3. **Error Handling & Observability:**
   - Silent failures, swallowed exceptions, unhelpful error messages, missing input validation at boundaries, or leaked internal details.
4. **Code Quality & Maintainability:**
   - Duplicated logic that should be extracted, overly long/deeply nested functions, inconsistent naming, violation of existing repo patterns, or unnecessary churn/deleted docstrings.
5. **Test Coverage & Quality:**
   - Does every Acceptance Criterion and edge case in the spec's `Test Plan` have meaningful unit/integration tests?
   - Are tests asserting real behavior (not trivially mocked or tautological)?

## Output Format

Group findings by severity (`Blocker` -> `Major` -> `Minor`), or report **No `Blocker` or `Major` findings** if clean:

- **`[Severity]` `path/to/file:line` — <Short Title>**
  - **Spec / Lens:** <AC# or lens name>
  - **Issue:** <What is wrong and why it matters>
  - **Fix:** <Concrete, minimal remediation>

## Execution Modes

- **Standalone mode:** Present the structured review report, summarize overall readiness (`Approve` vs. `Changes Requested`), and offer to apply fixes for `Blocker`/`Major` items.
- **Swarm / `s2-build` mode:** Return the structured findings immediately without prompting; `s2-build` (or `s2-agent-dev`) fixes all `Blocker` and `Major` findings and re-runs `unit_test_cmd` before proceeding.

## Done Criteria

- Full diff and generated spec were inspected, all five lenses were checked, and every finding includes `file:line`, severity, spec/lens reference, and concrete remediation.
