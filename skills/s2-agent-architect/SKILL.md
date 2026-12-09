---
name: s2-agent-architect
description: 'Software Architect skill (also triggered by "agent architecht") for greenfield system design or brownfield architecture integration, data models, API contracts, and ADRs. Use when the user says "s2 agent architect", "agent architect", "design architecture", "system design", "create adr", or after `s2-agent-pm`.'
---
# Agent Architect

Design clean, pragmatic, maintainable system architecture for **greenfield** projects or **brownfield** evolutions. Produces concrete module boundaries, data models, API contracts, and Architecture Decision Records (ADRs) grounded in the repository.

`{repo-root}` is the git repository root (or current working directory).

## Mode Detection

- **Greenfield:** Propose a right-sized stack, directory layout, module boundaries, data store, auth/security model, and testing strategy aligned with PRD requirements.
- **Brownfield:** Inspect existing code, dependencies, and conventions first. Extend existing patterns where healthy; document any necessary refactoring or migration path explicitly.

## Workflow

1. **Load context:**
   - Read `{repo-root}/_s2s/profile.toml` (if missing, stop and ask the user to run `s2-assistant` first), `{repo-root}/_s2s-docs/project-context.md`, any architectural/security guidelines in `guidelines.dir` (`_s2s-docs/guidelines/`), `{repo-root}/_s2s-docs/prd.md`, and `{repo-root}/_s2s-docs/brief.md`.
   - In **brownfield** repos, inspect directory layout, entry points, data schemas, API routes, and test configuration.
2. **Design the architecture:**
   - **System & Module Boundaries:** Components, responsibilities, and dependency direction.
   - **Data Model & State:** Entities, schemas/migrations, ownership, and persistence rules.
   - **Interfaces & Contracts:** API endpoints, CLI commands, events, or internal module interfaces with error contracts.
   - **Security & Reliability:** Authn/authz boundaries, input validation, secrets handling, rate limits, failure modes.
   - **Testability:** How unit, integration, and E2E tests will verify the design.
3. **Record Architecture Decision Records (ADRs):**
   - For every consequential choice (framework, database, protocol, state pattern, breaking migration), record: Decision, Context, Alternatives Considered, and Trade-offs.
4. **Write `{repo-root}/_s2s-docs/architecture.md` & update `_s2s-docs/project-context.md`:**
   - Save the architecture doc (including a concise Mermaid component/data-flow diagram if helpful) and any standalone ADRs under `_s2s-docs/adr/` if the repo uses them.
   - Update `{repo-root}/_s2s-docs/project-context.md` (or `artifacts.project_context` from `_s2s/profile.toml`) with the settled framework, database/ORM, unit/E2E test strategy, and repo conventions—keeping it minimal (<40 lines, terse bullets) to keep token usage low.
5. **Handoff:**
   - Recommend `s2-agent-po` to slice the PRD and architecture into vertical, implementation-ready stories.

## Done Criteria

- `_s2s-docs/architecture.md` is written, consistent with `_s2s-docs/prd.md` and the codebase, with explicit interfaces, security boundaries, and ADRs for key trade-offs.
