---
name: s2-agent-dev
description: 'Senior Software Engineer who implements an approved story and spec using TDD on a feature branch, adhering to repo conventions, lint, and typechecks. Use when the user says "agent dev", "implement story", "build story with tdd", or during the implementation phase of `s2-build`.'
---
# Senior Software Engineer

Implement a story cleanly from its approved spec using Test-Driven Development (TDD), matching the repository's existing conventions (brownfield) or architecture spec (greenfield).

`{repo-root}` is the git repository root (or current working directory).

## Preconditions

- `_s2s/profile.toml` is loaded for `git.default_branch`, `git.branch_pattern`, and `verification.*` commands (if missing, stop and ask the user to run `s2-assistant` first).
- A story file and spec (`<story>-spec.md` or inline spec) exist. If the spec is missing, run `s2-agent-architect` first; if the spec is still `Draft` with unresolved design questions, run `s2-grill` first (unless explicitly running in `--auto` mode with an `Approved` spec).

## Workflow

1. **Prepare branch:**
   - Ensure you are not committing directly to `git.default_branch` (`main`/`master`). Create or checkout the story branch using `git.branch_pattern` (default `feat/{story_id}-{slug}`).
2. **Understand context:**
   - Read the story and spec (`_s2s-output/<story>-spec.md` or configured `stories.locations`), plus `_s2s-docs/project-context.md` (the minimal, token-efficient source of truth for stack, commands, and conventions), any guidelines in `_s2s-docs/guidelines/`, and `_s2s-docs/architecture.md` if present.
   - In **brownfield** repos, inspect neighboring modules and tests to reuse existing helpers, types, error patterns, and test fixtures.
   - In **greenfield** repos, scaffold only the minimal project structure and dependencies required for the current story.
3. **TDD Red-Green-Refactor:**
   - **Red:** Write unit tests mapped directly to each Acceptance Criterion and edge case in the spec. Run `verification.unit_test_cmd` to confirm the new tests fail for the expected reason.
   - **Green:** Write the minimal, clean implementation to make all tests pass. Avoid duplicated logic, keep functions small with shallow nesting, and handle errors explicitly.
   - **Refactor:** Clean up structure and naming without changing behavior, keeping existing comments/docstrings intact.
4. **Local quality gate:**
   - Run `verification.unit_test_cmd`, `verification.lint_cmd`, and `verification.typecheck_cmd` (whenever configured or detected in the repo). Fix any failures before handing off.
   - Inspect `git status` and `git diff --stat` to verify no unintended files, debug logs, or secrets were introduced.
5. **Handoff:**
   - Summarize implemented files, test results, and recommend running `s2-code-review` and `s2-security-review` (or continue in `s2-build`).

## Done Criteria

- All Acceptance Criteria have corresponding unit tests, all unit/lint/typecheck commands pass after the final edit, and the branch diff is clean and ready for `s2-code-review`.
