---
name: s2-assistant
description: 'Interactive S2 guide that creates or updates `_s2s/profile.toml`, `_s2s/templates/`, `_s2s-docs/project-context.md`, and connectivity/guidelines setup (Jira, Azure DevOps, GitHub, Linear, Confluence/Notion, pasted docs, PR tools) via auto-detection and Q&A, then recommends which `s2-*` skill to run next. Use when the user says "s2 assistant", "create skill profile", "init s2 profile", "configure connectivity", "setup jira", "pull guidelines", "help", "what should I do next", or when `_s2s/profile.toml` is missing.'
---
# S2 Assistant

Your starting point for `spec-to-ship` (`s2-*`). Creates or updates `_s2s/profile.toml`, `_s2s/templates/`, and a minimal `_s2s-docs/project-context.md` so `s2-build` and `s2-ship` run with your repository's exact branch, changelog, PR, spec, and verification conventions, then guides you to the right `s2-*` skill for your **greenfield** or **brownfield** repository.

`{skill-root}` is the directory containing this `SKILL.md`. `{repo-root}` is the git repository root (`git rev-parse --show-toplevel`, or current working directory).

## Workflow

1. **Inspect repository state (read-only):**
   - Check `{repo-root}` for application source/manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `pom.xml`, `src/`) to determine **greenfield** vs. **brownfield**.
   - Check `{repo-root}/_s2s/` for `_s2s/profile.toml` and `_s2s/templates/`.
   - Check existing `_s2s-docs/` (`project-context.md`, `brief.md`, `prd.md`, `architecture.md`), `_s2s-output/` (or `stories.locations` in `_s2s/profile.toml`), and `git status` / current branch.

2. **Set up or update `_s2s/` Profile, Templates & Minimal `_s2s-docs/project-context.md`:**
   - Run this step when `_s2s/profile.toml` or `_s2s-docs/project-context.md` is missing, or when the user asks to configure/update the profile. If `_s2s/profile.toml` already exists and the user asks to update it, show diffs against current settings and confirm before overwriting.
   - Keep `_s2s-docs/project-context.md` **minimal** (<40 lines, terse bullets, no prose paragraphs or directory trees) so token usage stays low whenever `s2-agent-dev` and other skills load it.
   - **If Brownfield (existing codebase):**
     1. Run `uv run "{skill-root}/scripts/detect_profile.py" --repo-root "{repo-root}"` (or `python3` if `uv` is unavailable) to gather default branch, `git_remote` (`pr_provider`), stacks (`node`, `rust`, `python`, `go`, `java`), test/lint/typecheck commands, artifact/story paths, existing `CHANGELOG.md` or PR templates, and available CLIs (`gh`, `az`, `glab`, `acli`, `jira`, `linear`, security scanners).
     2. Dispatch **read-only sub-agent(s)** (if supported by the host; otherwise perform a targeted read-only scan) to inspect entry points, persistence/ORM, test setup, and key conventions/constraints.
     3. Ask about **Connectivity & Guidelines** (skipping anything already answered, and confirming detected defaults):
        - **Work Item Management (`[work_items]`):** `local` (markdown in `_s2s-output/`), `jira`, `azure_devops`, `github` (Issues), `linear`, or `custom` (other). If external, ask transport (`mcp`, `cli`, or `api` via env var—never store raw tokens/passwords in `profile.toml`), MCP server/project key/base URL, and `sync_mode` (`pull_only` vs. `pull_and_update` for status/PR comments).
        - **PR / Git Hosting (`[pr]`):** Confirm detected `pr_provider` (`github`, `azure_devops`, `gitlab`, `bitbucket`, `custom`, or `manual`) and preferred `transport` (`auto`, `cli`, `mcp`, or `manual`).
        - **Guidelines & Knowledge Base (`[guidelines]`):** Ask if they want to pull engineering/product guidelines from a connected tool (e.g., Confluence, Notion, Azure Wiki, URL) or **paste a document** now. Save/cache pulled or pasted documents as markdown in `{repo-root}/_s2s-docs/guidelines/` and record their non-secret source descriptors in `[guidelines].sources` so downstream skills (`s2-agent-architect`, `s2-agent-dev`, `s2-code-review`, `s2-security-review`, `s2-build`) use them automatically.
     4. Present one scannable summary of the proposed `_s2s/profile.toml` settings (`default_branch`, `branch_pattern`, `story_locations`, `spec_mode`, `changelog_path`, `pr.*`, `work_items.*`, `guidelines.*`, `unit_test_cmd`, `e2e_test_cmd`, `security.scanners`) and minimal `_s2s-docs/project-context.md` draft to the user for **review**, and ask them to **confirm** (or adjust) before creating files.
     5. Once confirmed, render `"{skill-root}/assets/profile.toml.tmpl"` to `{repo-root}/_s2s/profile.toml`, copy missing templates from `"{skill-root}/assets/spec.md.tmpl"`, `"{skill-root}/assets/pr.md.tmpl"`, and `"{skill-root}/assets/changelog.md.tmpl"` into `{repo-root}/_s2s/templates/` (`spec.md`, `pr.md`, `changelog.md`) without overwriting existing custom templates unless requested, and scaffold `{repo-root}/_s2s-docs/project-context.md` (from `"{skill-root}/assets/project-context.md.tmpl"` if missing). Verify `_s2s/profile.toml` parses cleanly.
   - **If Greenfield (new/empty project):**
     1. Ask the user for project details **one by one** (one question per turn, waiting for each answer and skipping any detail already provided):
        - **Goal & domain:** What are you building? (1–2 sentences)
        - **Tech stack:** Language/runtime, framework, and package manager
        - **Persistence:** Database / ORM, or `none`
        - **Verification commands:** Unit test, E2E, lint/typecheck commands (or accept stack defaults)
        - **Workflow conventions:** Default branch, branch pattern, story location, and any key constraints
        - **Connectivity & Guidelines:** Work item management (`local`, `jira`, `azure_devops`, `github`, `linear`, or `custom` + transport/sync_mode), PR hosting (`github`, `azure_devops`, `gitlab`, `bitbucket`, `custom`, or `manual`), and any guidelines to pull (Confluence/Notion/Wiki/URL) or paste into `_s2s-docs/guidelines/` (never store secrets in `profile.toml`).
     2. Present a **compact summary** of the proposed `_s2s/profile.toml` and minimal `_s2s-docs/project-context.md`, and ask the user to **confirm** before saving.
     3. Once confirmed, render `"{skill-root}/assets/profile.toml.tmpl"` to `{repo-root}/_s2s/profile.toml`, copy missing templates (`spec.md`, `pr.md`, `changelog.md`) from `"{skill-root}/assets/"` into `{repo-root}/_s2s/templates/`, save any pulled/pasted guidelines into `{repo-root}/_s2s-docs/guidelines/`, and save `{repo-root}/_s2s-docs/project-context.md` (using `"{skill-root}/assets/project-context.md.tmpl"`). Verify `_s2s/profile.toml` parses cleanly.
   - **Updating connectivity or refreshing guidelines later:** If `_s2s/profile.toml` already exists and the user asks to configure/update connectivity or refresh/add guidelines, inspect current `[work_items]`, `[pr]`, and `[guidelines]`, pull/paste any updated docs into `_s2s-docs/guidelines/`, show diffs to `_s2s/profile.toml`, and confirm before writing.

3. **Determine user intent & recommend the tailored skill path:**
   - **Greenfield (New Project / Idea):**
     1. `s2-agent-analyst` — Clarify the problem, users, and scope; create the story file (and `_s2s-docs/brief.md`).
     2. `s2-agent-pm` — Create prioritized requirements, epics, and milestones (`_s2s-docs/prd.md`).
     3. `s2-agent-architect` — Design system boundaries, data model, and APIs (`_s2s-docs/architecture.md`) or validate a story and create its technical spec (`<story>-spec.md`).
     4. `s2-agent-po` — Slice epics into ready-to-build stories (`_s2s-output/`).
     5. `s2-build` — Deliver each story end-to-end (grill, dev, code/security review, QA, ship).
   - **Brownfield (New Feature or Epic in Existing Repo):**
     1. `s2-agent-analyst` — Analyze existing codebase impact and constraints; create the story file (and `_s2s-docs/brief.md`).
     2. `s2-agent-pm` / `s2-agent-architect` — Define epic scope (`_s2s-docs/prd.md`), or validate the story and create its technical spec (`<story>-spec.md`).
     3. `s2-agent-po` — Slice into vertical stories with Acceptance Criteria (if breaking down a larger epic).
     4. `s2-build` — Implement, review, test, and ship each story.
   - **Ready Story (Greenfield or Brownfield):**
     - Run `s2-build` (orchestrates `s2-grill` -> `s2-agent-dev` -> `s2-code-review` + `s2-security-review` -> `s2-agent-qa` -> `s2-ship`).
   - **Work Already In Progress:**
     - Uncommitted/unreviewed code -> `s2-code-review` + `s2-security-review` -> `s2-agent-qa` -> `s2-ship`.

4. **Offer immediate next step:**
   - Summarize repo status in 2–3 bullets, name the single best next skill to run, and ask if the user wants to start it now.

## Done Criteria

- `_s2s/profile.toml` and minimal `_s2s-docs/project-context.md` exist and were confirmed by the user (or already existed), repository state is summarized accurately, and the immediate next `s2-*` skill is offered.
