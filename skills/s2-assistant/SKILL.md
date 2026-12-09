---
name: s2-assistant
description: 'Interactive S2 guide that checks/sets up `_s2s/profile.toml` and minimal `_s2s-docs/project-context.md` (via sub-agent review for brownfield or one-by-one Q&A for greenfield) and recommends which `s2-*` skill to run next. Use when the user says "s2 assistant", "help", "what should I do next", "how do I start", or when `_s2s/profile.toml` is missing.'
---
# S2 Assistant

Your starting point for `spec-to-ship` (`s2-*`). Ensures `_s2s/profile.toml` and a minimal `_s2s-docs/project-context.md` are set up and confirmed, then guides you to the right `s2-*` skill for your **greenfield** or **brownfield** repository.

`{repo-root}` is the git repository root (or current working directory).

## Workflow

1. **Inspect repository state (read-only):**
   - Check `{repo-root}` for application source/manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `pom.xml`, `src/`) to determine **greenfield** vs. **brownfield**.
   - Check `{repo-root}/_s2s/` for `_s2s/profile.toml` and `_s2s/templates/`.
   - Check existing `_s2s-docs/` (`project-context.md`, `brief.md`, `prd.md`, `architecture.md`), `_s2s-output/` (or `stories.locations` in `_s2s/profile.toml`), and `git status` / current branch.

2. **Set up `_s2s/` Profile & Minimal `_s2s-docs/project-context.md` (when missing):**
   - Keep `_s2s-docs/project-context.md` **minimal** (<40 lines, terse bullets, no prose paragraphs or directory trees) so token usage stays low whenever `s2-agent-dev` and other skills load it.
   - **If Brownfield (existing codebase):**
     1. Run `s2-profile` detection (`detect_profile.py --repo-root "{repo-root}"`) to gather default branch, stacks, test/lint/typecheck commands, and artifact paths.
     2. Dispatch **read-only sub-agent(s)** (if supported by the host; otherwise perform a targeted read-only scan) to inspect entry points, persistence/ORM, test setup, and key conventions/constraints.
     3. Present the proposed `_s2s/profile.toml` settings and minimal `_s2s-docs/project-context.md` draft to the user for **review**, and ask them to **confirm** (or adjust) before creating files.
     4. Once confirmed, create `_s2s/profile.toml`, `_s2s/templates/` (`spec.md`, `pr.md`, `changelog.md`), and `_s2s-docs/project-context.md`.
   - **If Greenfield (new/empty project):**
     1. Ask the user for project details **one by one** (one question per turn, waiting for each answer and skipping any detail already provided):
        - **Goal & domain:** What are you building? (1–2 sentences)
        - **Tech stack:** Language/runtime, framework, and package manager
        - **Persistence:** Database / ORM, or `none`
        - **Verification commands:** Unit test, E2E, lint/typecheck commands (or accept stack defaults)
        - **Workflow conventions:** Default branch, branch pattern, story location, and any key constraints
     2. Present a **compact summary** of the proposed `_s2s/profile.toml` and minimal `_s2s-docs/project-context.md`, and ask the user to **confirm** before saving.
     3. Once confirmed, save `_s2s/profile.toml`, `_s2s/templates/`, and `_s2s-docs/project-context.md`.

3. **Determine user intent & recommend the tailored skill path:**
   - **Greenfield (New Project / Idea):**
     1. `s2-agent-analyst` — Clarify the problem, users, and scope (`_s2s-docs/brief.md`).
     2. `s2-agent-pm` — Create prioritized requirements, epics, and milestones (`_s2s-docs/prd.md`).
     3. `s2-agent-architect` — Design system boundaries, data model, and APIs (`_s2s-docs/architecture.md`).
     4. `s2-agent-po` — Slice epics into ready-to-build stories (`_s2s-output/`).
     5. `s2-build` — Deliver each story end-to-end (grill, dev, code/security review, QA, ship).
   - **Brownfield (New Feature or Epic in Existing Repo):**
     1. `s2-agent-analyst` — Analyze existing codebase impact and constraints (`_s2s-docs/brief.md`).
     2. `s2-agent-pm` / `s2-agent-architect` — Define epic scope and integration design (skip if small, single-story change).
     3. `s2-agent-po` — Slice into vertical stories with Acceptance Criteria.
     4. `s2-build` — Implement, review, test, and ship each story.
   - **Ready Story (Greenfield or Brownfield):**
     - Run `s2-build` (orchestrates `s2-grill` -> `s2-agent-dev` -> `s2-code-review` + `s2-security-review` -> `s2-agent-qa` -> `s2-ship`).
   - **Work Already In Progress:**
     - Uncommitted/unreviewed code -> `s2-code-review` + `s2-security-review` -> `s2-agent-qa` -> `s2-ship`.

4. **Offer immediate next step:**
   - Summarize repo status in 2–3 bullets, name the single best next skill to run, and ask if the user wants to start it now.

## Done Criteria

- `_s2s/profile.toml` and minimal `_s2s-docs/project-context.md` exist and were confirmed by the user (or already existed), repository state is summarized accurately, and the immediate next `s2-*` skill is offered.
