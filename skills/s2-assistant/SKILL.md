---
name: s2-assistant
description: 'Interactive S2 guide that inspects a greenfield or brownfield repository and recommends which `s2-*` skill to run next to build stories, features, or epics end-to-end. Use when the user says "s2 assistant", "help", "what should I do next", "how do I start", or asks which skill to use.'
---
# S2 Assistant

Guide the user to the right `spec-to-ship` (`s2-*`) skill for their current repository state—whether they are starting a **greenfield** project, evolving a **brownfield** codebase, or building **stories, features, or epics** end-to-end.

`{repo-root}` is the git repository root (or current working directory).

## Workflow

1. **Inspect repository state (read-only):**
   - Check `{repo-root}` for application source/manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `src/`) to determine **greenfield** vs. **brownfield**.
   - Check for existing S2 artifacts: `.s2/profile.toml`, `docs/` (`project-context.md`, `brief.md`, `prd.md`, `architecture.md`), and `implementation-artifacts/` (or `stories.locations` in `.s2/profile.toml`).
   - Check `git status` and current branch to see if implementation is already in progress.
2. **Determine user intent:**
   - If the user already stated their goal (e.g., "new app", "add a feature", "plan an epic", "build a story", "review my changes"), map it directly. Otherwise, ask concisely what they want to build or ship.
3. **Recommend the tailored skill path:**
   - **Greenfield (New Project / Idea):**
     1. `s2-agent-analyst` — Clarify the problem, users, and scope (`docs/brief.md`).
     2. `s2-agent-pm` — Create prioritized requirements, epics, and milestones (`docs/prd.md`).
     3. `s2-agent-architect` — Design system boundaries, data model, and APIs (`docs/architecture.md`).
     4. `s2-agent-po` — Slice epics into ready-to-build stories (`implementation-artifacts/`).
     5. `s2-build` — Deliver each story end-to-end (profile, grill, dev, code/security review, QA, ship).
   - **Brownfield (New Feature or Epic in Existing Repo):**
     1. `s2-profile` — Auto-detect stack, test commands, branch, and PR conventions (`.s2/profile.toml`) if missing.
     2. `s2-agent-analyst` — Analyze existing codebase impact and constraints (`docs/brief.md`).
     3. `s2-agent-pm` / `s2-agent-architect` — Define epic scope and integration design (skip if small, single-story change).
     4. `s2-agent-po` — Slice into vertical stories with Acceptance Criteria.
     5. `s2-build` — Implement, review, test, and ship each story.
   - **Ready Story (Greenfield or Brownfield):**
     - Run `s2-build` (orchestrates `s2-grill` -> `s2-agent-dev` -> `s2-code-review` + `s2-security-review` -> `s2-agent-qa` -> `s2-ship`).
   - **Work Already In Progress:**
     - Uncommitted/unreviewed code -> `s2-code-review` + `s2-security-review` -> `s2-agent-qa` -> `s2-ship`.
4. **Offer immediate next step:**
   - Present the current repo status in 2–3 bullets, name the single best next skill to run, and ask if the user wants to start it now.

## Done Criteria

- Repository state is summarized accurately, the right `s2-*` path for greenfield/brownfield (story, feature, or epic) is explained in plain language, and the immediate next skill is offered.
