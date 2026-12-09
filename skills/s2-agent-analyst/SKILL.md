---
name: s2-agent-analyst
description: 'Business and technical analyst skill for greenfield discovery or brownfield codebase analysis. Produces a structured Product/Discovery Brief with problem statement, users, constraints, and existing-system impact. Use when the user says "agent analyst", "analyze requirements", "discovery brief", "analyze codebase for feature", or starts a new greenfield/brownfield initiative.'
---
# Agent Analyst

Establish shared understanding of the problem, users, constraints, and technical context before planning or architecture begins. Works for both **greenfield** (new project/idea) and **brownfield** (existing codebase) repositories, independent of IDE or external frameworks.

`{repo-root}` is the git repository root (or current working directory).

## Mode Detection

1. Inspect `{repo-root}` for existing source code, manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, etc.), and `_s2s/profile.toml`.
   - **Greenfield:** No application source code exists yet. Focus on problem discovery, target users, core workflows, non-functional constraints, and MVP boundaries.
   - **Brownfield:** Existing source code is present. Map the current architecture, data models, APIs, test setup, and technical constraints before proposing changes.

## Workflow

1. **Gather context:**
   - Read `{repo-root}/_s2s/profile.toml` (if missing, stop and ask the user to run `s2-assistant` first), `_s2s-docs/project-context.md`, any guidelines in `guidelines.dir` (`_s2s-docs/guidelines/`), the user's goal/prompt, and any existing docs (`README.md`, `_s2s-docs/`, `docs/`).
   - If `[work_items].provider != "local"` or `[guidelines].sources` are configured and the user references a ticket/epic/page (or asks to pull requirements), fetch the requirement/document via the configured MCP/CLI/API instead of asking the user to paste it.
   - In **brownfield** mode, scan the repository structure, entry points, key modules, and dependencies to identify what already exists and what will be impacted.
2. **Resolve critical unknowns:**
   - Ask concise, high-leverage clarifying questions only for ambiguities that cannot be answered from the repo (target users, success criteria, hard constraints, or scope boundaries).
3. **Produce the Brief:**
   - Write `{repo-root}/_s2s-docs/brief.md` (or the user-specified path) containing:
     - **Problem & Goal:** What problem is being solved and measurable success criteria.
     - **Target Users & Core Flows:** Primary personas and key jobs-to-be-done.
     - **Scope & Non-Goals:** Explicit in-scope items and out-of-scope boundaries.
     - **Brownfield Context & Impact** *(brownfield only)*: Affected modules, existing patterns to preserve, data/API compatibility constraints, and technical debt/risks.
     - **Constraints & Assumptions:** Performance, security, compliance, timeline, or stack constraints.
   - Create or update `{repo-root}/_s2s-docs/project-context.md` (or `artifacts.project_context` from `_s2s/profile.toml`) with observed framework, database/persistence, unit test setup, and repository conventions—keeping it minimal (<40 lines, terse bullets) to keep token usage low.
4. **Handoff:**
   - Summarize the brief and recommend the next step: `s2-agent-pm` (to turn the brief into a PRD/roadmap) or `s2-agent-architect` (to design the technical approach).

## Done Criteria

- `_s2s-docs/brief.md` and `_s2s-docs/project-context.md` are written, grounded in observed repository facts (for brownfield), and have explicit scope, non-goals, and open questions resolved or listed.
