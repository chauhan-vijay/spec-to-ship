---
name: s2-profile
description: 'Creates or updates a repo-local S2 profile (`_s2s/profile.toml`) and templates for branch naming, changelog, PRs, specs, and verification commands. Use when the user says "create skill profile", "init s2 profile", "configure story swarm", or when invoked by `s2-assistant`.'
---
# S2 Profile

Create `_s2s/profile.toml`, `_s2s/templates/`, and a minimal `_s2s-docs/project-context.md` so `s2-build` and `s2-ship` run with your repository's exact branch, changelog, PR, spec, and verification conventions without re-asking each run. For guided greenfield/brownfield setup with project-context review, prefer `s2-assistant`.

`{skill-root}` is the directory containing this `SKILL.md`. `{repo-root}` is the git repository root (`git rev-parse --show-toplevel`, or current working directory).

## Workflow

1. **Auto-detect repo traits:** Run `uv run "{skill-root}/scripts/detect_profile.py" --repo-root "{repo-root}"` (or `python3` if `uv` is unavailable). It inspects git default branch, package managers/stacks (`node`, `rust`, `python`, `go`, `java`), test/lint scripts, artifact/story directories (`_s2s-output`, `implementation-artifacts`, `docs/stories`, etc.), existing `CHANGELOG.md` or PR templates, and available security CLIs.
2. **Present compact defaults:** Show one scannable summary of detected values (`default_branch`, `branch_pattern`, `story_locations`, `spec_mode`, `changelog_path`, `pr_template_path`, `unit_test_cmd`, `e2e_test_cmd`, `security.scanners`) and ask once whether to accept or customize any field. If `_s2s/profile.toml` already exists, show diffs against current settings and confirm before overwriting.
3. **Write profile, templates, and minimal project context:**
   - Render `"{skill-root}/assets/profile.toml.tmpl"` with confirmed values to `{repo-root}/_s2s/profile.toml`.
   - Copy missing templates from `"{skill-root}/assets/spec.md.tmpl"`, `"{skill-root}/assets/pr.md.tmpl"`, and `"{skill-root}/assets/changelog.md.tmpl"` into `{repo-root}/_s2s/templates/` (`spec.md`, `pr.md`, `changelog.md`) without overwriting existing custom templates unless requested.
   - If `{repo-root}/_s2s-docs/project-context.md` does not exist, scaffold it from `"{skill-root}/assets/project-context.md.tmpl"` with detected stack/test commands—keeping it minimal (<40 lines, terse bullets) to control token usage during `s2-agent-dev`.
4. **Verify:** Confirm `_s2s/profile.toml` parses cleanly and report the created/updated file paths.
