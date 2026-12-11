---
name: s2-build
description: 'Orchestrates the end-to-end S2 from greenfield/brownfield discovery or an existing story to a verified PR: optional brief/PRD/architecture/story slicing, spec creation, grill gate, TDD implementation (`s2-agent-dev`), parallel `s2-code-review` and `s2-security-review`, QA verification (`s2-agent-qa`), and `s2-ship`. Use when the user says "s2 build", "story swarm", "implement next story", "build end to end", or hands over a story file.'
---
# S2 Build

End-to-end story and feature orchestrator for **greenfield** and **brownfield** repositories. Works in any agent/IDE (`npx skills`) with **zero external framework dependencies**—orchestrating the native `spec-to-ship` (`s2-*`) role and workflow skills directly.

`{skill-root}` is the directory containing this `SKILL.md`. `{repo-root}` is the git repository root (or current working directory).

## Phases

0. **Optional Discovery & Backlog Bootstrap (Greenfield or New Feature):**
   - If the user provides a raw idea/feature instead of a story, or no stories exist in `stories.locations`:
     - Run `s2-agent-analyst` (`_s2s-docs/brief.md`, `_s2s-docs/project-context.md`) -> `s2-agent-pm` (`_s2s-docs/prd.md`) -> `s2-agent-architect` (`_s2s-docs/architecture.md`) -> `s2-agent-po` (`_s2s-output/`).
   - Skip directly to Phase 1 when a story already exists.
1. **Profile, Guidelines & Story Resolution:**
   - Load `{repo-root}/_s2s/profile.toml` (if missing, stop and ask the user to run `s2-assistant` first), `_s2s-docs/project-context.md`, and any cached guidelines in `guidelines.dir` (`_s2s-docs/guidelines/`).
   - **Local or External Work Item:**
     - If the user passed a local story path/ID, load it.
     - If the user passed an external work item ID/key/URL (e.g., Jira `PROJ-123`, ADO `#456`, GitHub `#12`, Linear `ENG-42`)—or `[work_items].provider != "local"` and no local pending story is selected—pull the work item (title, description, acceptance criteria, comments, linked epic/docs) via the configured `[work_items]` `transport` (`mcp`, `cli`, or `api` with `auth_env`), and materialize it as `_s2s-output/<id>-<slug>.md` (with `External ID`, `External URL`, and `Provider` metadata). If `[work_items].sync_mode == "pull_and_update"`, transition the external work item to `status_on_start`.
     - Otherwise, scan `stories.locations` for the highest-priority pending story matching `stories.pending_statuses` and confirm the selection if ambiguous.
2. **Spec & Grill Gate:**
   - Invoke `s2-agent-architect` (or create/update `<story-stem>-spec.md` / inline spec using `_s2s/templates/spec.md` when present) to validate the story file and produce the technical spec document in `_s2s-output/`.
   - Unless `--auto` is passed and the spec status is already `Approved`, invoke `s2-grill` (with user approval when running standalone) to resolve open design questions and edge cases with the user and record settled decisions in the spec.
3. **Branch & Implementation (`s2-agent-dev`):**
   - Create/checkout the story branch from `git.default_branch` using `git.branch_pattern`.
   - Invoke `s2-agent-dev` to write failing unit tests from Acceptance Criteria first, implement minimal clean code, and pass `verification.unit_test_cmd`, `lint_cmd`, and `typecheck_cmd`.
4. **Swarm Review (`s2-code-review` + `s2-security-review`):**
   - Dispatch `s2-code-review` (dev diff vs. generated spec) and `s2-security-review` (CVE/CVA + OWASP/SAST) in parallel if the host supports subagents, or sequentially otherwise. See `"{skill-root}/references/swarm-phases.md"`.
   - Fix all `Blocker`/`Major` code findings and `Critical`/`High` (and `fail_on_severity`) security findings, then re-run unit tests.
5. **QA Verification (`s2-agent-qa`) & Ship (`s2-ship`):**
   - Invoke `s2-agent-qa` to run `verification.e2e_test_cmd` (or targeted integration/E2E checks) and verify every Acceptance Criterion (`PASS` sign-off required).
   - Update story/spec status to `Done`, then invoke `s2-ship` to update the changelog, commit, push, open the PR to `git.default_branch`, and (when `[work_items].sync_mode == "pull_and_update"`) sync status/PR link back to the external work item.
