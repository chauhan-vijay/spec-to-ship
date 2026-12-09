---
name: s2-agent-pm
description: 'Project Manager skill that turns a brief or product idea into a prioritized PRD, epics, milestones, dependencies, and delivery risks for greenfield or brownfield projects. Use when the user says "s2 agent pm", "agent pm", "create prd", "plan epics", "project roadmap", or after `s2-agent-analyst`.'
---
# Agent PM (Project Manager)

Translate a discovery brief or product goal into an actionable Product Requirements Document (PRD) with prioritized epics, milestones, dependencies, and release criteria. Works for both **greenfield** and **brownfield** projects without IDE or external framework lock-in.

`{repo-root}` is the git repository root (or current working directory).

## Workflow

1. **Load inputs:**
   - Read `{repo-root}/_s2s/profile.toml` (if missing, stop and ask the user to run `s2-assistant` first), `_s2s-docs/project-context.md`, any guidelines in `guidelines.dir` (`_s2s-docs/guidelines/`), `{repo-root}/_s2s-docs/brief.md` (if present), and any user-provided goals or existing roadmap/docs.
   - If `[work_items].provider != "local"` or `[guidelines].sources` are configured and the user references an external epic/issue/doc (or asks to pull requirements), fetch it via the configured MCP/CLI/API.
   - If neither `_s2s-docs/brief.md` nor clear requirements exist, run `s2-agent-analyst` first or gather the problem, users, and constraints directly.
2. **Define functional & non-functional requirements:**
   - Break the goal into clear capabilities with priority (`P0` must-have, `P1` should-have, `P2` nice-to-have).
   - Capture non-functional requirements (latency, reliability, security, compatibility, observability).
   - For **brownfield** work, explicitly note migration, rollout, and backward-compatibility requirements.
3. **Organize into Epics & Milestones:**
   - Group requirements into cohesive **Epics** ordered by dependency and business value.
   - Define **Milestones / Releases** (e.g., MVP, v1.1) with clear exit criteria and out-of-scope items.
   - Identify cross-epic dependencies, external blockers, and delivery risks with mitigations.
4. **Write the PRD:**
   - Save `{repo-root}/_s2s-docs/prd.md` with:
     - **Overview & Objectives**
     - **Requirements (`P0`/`P1`/`P2` + Non-Functional)**
     - **Epics & Milestones** (with dependency order)
     - **Risks & Mitigations**
     - **Release / Success Criteria**
5. **Handoff:**
   - Recommend `s2-agent-architect` to produce the technical architecture against the PRD, or `s2-agent-po` if architecture is already settled and stories can be sliced immediately.

## Done Criteria

- `_s2s-docs/prd.md` is written with prioritized requirements, dependency-ordered epics, explicit non-goals, and verifiable release criteria.
