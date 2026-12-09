# Spec to Ship

**Turn a product idea or backlog story into tested, reviewed, and shipped software—with a consistent AI team that works in any editor.**

**Spec to Ship** is a reusable package of AI delivery skills (`s2-*`) that brings structure, quality gates, and repeatability to software delivery. Whether you are launching a brand-new product (**greenfield**) or adding features to an existing system (**brownfield**), it guides AI assistants through the same disciplined lifecycle a high-performing product and engineering team follows—without locking you into a specific IDE or external framework.

---

## Why Spec to Ship?

- **Predictable delivery from idea to release:** Every feature moves through clear stages—discovery, planning, design, story slicing, building, review, testing, and shipping—so nothing gets skipped.
- **Built for both new and existing products:** Starts cleanly on an empty repository or adapts to your existing codebase, conventions, and release workflow.
- **No tool or vendor lock-in:** Works across Cursor, Claude Code, Antigravity, Codex, and Gemini CLI, with zero dependency on external frameworks.
- **Quality and safety built in:** Every change is stress-tested for unclear requirements *before* coding begins, and checked for quality, security, and acceptance criteria *before* it ships.
- **Extensible for your team:** Install the standard delivery team in any repository, and create your own custom `s2-*` skills whenever your workflow needs them.

---

## How a Feature Moves from Spec to Ship

```text
1. Understand the Goal       →  s2-agent-analyst     (Product / Discovery Brief)
2. Plan the Roadmap          →  s2-agent-pm          (Requirements, Epics & Risks)
3. Design the Solution       →  s2-agent-architect   (System Design & Key Decisions)
4. Slice into Stories        →  s2-agent-po          (Ready-to-Build User Stories)
5. Build End-to-End          →  s2-build             (Orchestrates Steps 6–10)
   ├─ 6. Match Repo Rules    →  s2-profile           (Project Setup & Templates)
   ├─ 7. Clarify Edge Cases  →  s2-grill             (Resolve Open Questions Early)
   ├─ 8. Build & Test        →  s2-agent-dev         (Implement with Automated Tests)
   ├─ 9. Review & Secure     →  s2-code-review + s2-security-review
   └─ 10. Verify & Release   →  s2-agent-qa + s2-ship (Sign-Off, Changelog & PR)
```

---

## Meet Your AI Delivery Team

### Product & Planning Roles
- **`s2-agent-analyst`** — Clarifies the business problem, target users, scope boundaries, and (for existing products) how new work affects what you already have.
- **`s2-agent-pm`** *(Project Manager)* — Turns the brief into a structured plan with prioritized requirements, milestones, dependencies, and delivery risks.
- **`s2-agent-architect`** — Designs how the pieces fit together, defines clear interfaces, and documents important technical trade-offs so future teams know *why* decisions were made.
- **`s2-agent-po`** *(Product Owner)* — Breaks big plans into small, independently deliverable stories with clear, testable acceptance criteria.

### Build, Quality & Release Roles
- **`s2-agent-dev`** — Builds each story step-by-step with automated tests so new features work reliably and follow your project's standards.
- **`s2-agent-qa`** — Independently verifies every acceptance criterion and edge case, issuing a clear `PASS` or `FAIL` sign-off before anything is released.

### Workflow & Quality Gates
- **`s2-assistant`** — Your starting point: inspects your project (new or existing) and guides you on which `s2-*` skill to run next to build a story, feature, or epic.
- **`s2-build`** — Runs the end-to-end story delivery flow from start to finish.
- **`s2-profile`** — Learns your repository's conventions once (branches, release notes, pull requests, test commands) so every run follows your team's rules.
- **`s2-grill`** — Interviews you on open questions and edge cases *before* coding starts, recording every decision in the spec.
- **`s2-code-review`** — Reviews the proposed changes against the agreed spec and quality standards to catch gaps early.
- **`s2-security-review`** — Checks dependencies and code changes for common security risks and vulnerabilities before release.
- **`s2-ship`** — Updates release notes, packages the verified work cleanly, and prepares the pull request for review.

---

## Where Artifacts Live

- **`docs/`** — Planning and shared repository context: `project-context.md` (framework, database, unit test setup, conventions), `brief.md`, `prd.md`, and `architecture.md`.
- **`_implement-artifacts/`** — Story files and generated `<story>-spec.md` specifications.
- **`.s2/`** — Auto-detected repository profile (`profile.toml`) and templates (`spec.md`, `pr.md`, `changelog.md`).

---

## Where Artifacts Live

- **`docs/`** — Planning and shared repository context: `project-context.md` (framework, database, unit test setup, conventions), `brief.md`, `prd.md`, and `architecture.md`.
- **`implementation-artifacts/`** — Story files and generated `<story>-spec.md` specifications.
- **`.s2/`** — Auto-detected repository profile (`profile.toml`) and templates (`spec.md`, `pr.md`, `changelog.md`).

---

## Quick Start

Install all Spec to Ship skills into any project repository using `npx skills`. It automatically places skills into `.agents/skills/` (or your IDE-specific folder such as `.cursor/skills/` or `.claude/skills/`) so every `s2-*` skill is ready to run from your AI agent window:

```bash
# Install directly from GitHub
npx skills add chauhan-vijay/spec-to-ship --skill '*'

# Or using the full GitHub URL or a local clone path
npx skills add https://github.com/chauhan-vijay/spec-to-ship --skill '*'
```

`npx skills` discovers your skills automatically by scanning the `skills/*/SKILL.md` directory in the GitHub repo (no central registry required).

*(Optional offline/local fallback: `python3 scripts/install.py --target /path/to/your-repo --ide all`)*

Create a new custom skill for your repository:

```bash
python3 scripts/install.py --new-skill s2-my-custom-skill --target /path/to/your-repo
```

Validate all skills in this package:

```bash
python3 scripts/install.py --validate
```
