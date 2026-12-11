# Spec to Ship

**Turn product ideas and backlog stories into tested, reviewed, and release-ready software—with a consistent AI delivery team that works in any editor.**

**Spec to Ship** gives product and engineering teams a repeatable software delivery workflow powered by specialized AI skills (`s2-*`). Whether you are launching a brand-new product or evolving an existing codebase, it guides your AI assistant through the same disciplined stages a high-performing team follows—from discovery and planning to implementation, review, verification, and release—without locking you into a specific IDE or framework.

---

## Why Spec to Ship?

- **Predictable delivery from idea to release:** Every feature moves through clear, structured stages so requirements, design decisions, testing, and security checks are never skipped.
- **Built for both new and existing products:** Guides you step by step when starting from scratch, or inspects your existing codebase with you to match your team's conventions before writing code.
- **Fast and cost-conscious:** Captures only the essential project context needed during development, keeping AI sessions focused and token usage under control.
- **Works where your team works:** Runs in Cursor, Claude Code, Antigravity, Codex, and Gemini CLI with zero external framework dependencies.
- **Built-in quality and safety:** Clarifies edge cases *before* coding starts and verifies code quality, security, and acceptance criteria *before* anything ships.

---

## How to Use

### 1. Add the skills to your project

```bash
npx skills add chauhan-vijay/spec-to-ship --skill '*'
```

### 2. Start with `s2-assistant`

Open your AI assistant and run **`s2-assistant`** first. It checks whether your project is already configured and walks you through a quick, confirmed setup:
- **Existing project (Brownfield):** Reviews your codebase, summarizes your stack and conventions for confirmation, and saves your project profile and minimal context.
- **New project (Greenfield):** Asks for your project details one by one, shares a summary for confirmation, and saves your starting setup.
- **Connectivity & Guidelines (Optional):** Configures work item management (Jira, Azure DevOps, GitHub Issues, Linear, or custom via MCP/CLI/API), PR hosting (`gh`, `az`, `glab`, Bitbucket, MCP, or custom), and pulls or pastes team guidelines (Confluence, Notion, Wiki, or pasted docs) into `_s2s-docs/guidelines/` so `s2-build` and other skills can pull requirements directly.

### 3. Build and ship

Once set up, **`s2-assistant`** recommends the exact skill to run next based on where you are—or you can run any stage directly:
- **Starting from an idea:** `s2-agent-analyst` → `s2-agent-pm` → `s2-agent-architect` → `s2-agent-po` → `s2-build`
- **Delivering a ready story:** `s2-build` handles spec hardening, test-driven development, code and security reviews, QA sign-off, and pull request creation.

---

## Skills

| Skill | Stage | What It Does |
| --- | --- | --- |
| `s2-assistant` | Getting Started | Sets up your project profile, templates, and context with confirmation, then guides you to the right next skill. |
| `s2-agent-analyst` | Discovery & Story | **Senior Business & Technical Analyst** — Gathers context, optionally runs `s2-grill` with user approval, and creates the story file (and discovery brief when needed). |
| `s2-agent-pm` | Planning | **Senior Project Manager** — Turns the brief into prioritized requirements, epics, milestones, and delivery risks. |
| `s2-agent-architect` | Spec & Design | **Principal Software Architect** — Validates a story file and creates its technical spec (`<story>-spec.md`), optionally invoking `s2-grill` with user approval; also designs system architecture and ADRs. |
| `s2-agent-po` | Backlog | **Senior Product Owner** — Breaks plans into small, independently deliverable stories with clear acceptance criteria. |
| `s2-build` | Delivery | Orchestrates end-to-end story delivery from spec review through release. |
| `s2-grill` | Quality Gate | Resolves open questions and edge cases with you before implementation begins. |
| `s2-agent-dev` | Build | **Senior Software Engineer** — Implements each story with automated tests following your project's standards. |
| `s2-code-review` | Quality Gate | Reviews changes against the agreed spec, acceptance criteria, and quality standards. |
| `s2-security-review` | Quality Gate | Checks dependencies and code changes for vulnerabilities and security risks. |
| `s2-agent-qa` | Quality Gate | **Senior QA Engineer** — Verifies every acceptance criterion and issues a clear `PASS` or `FAIL` sign-off. |
| `s2-ship` | Release | Updates release notes, packages verified work, and prepares the pull request. |

---

## Where Artifacts Live

| Folder | Purpose |
| --- | --- |
| **`_s2s/`** | Project profile and reusable templates for specs, pull requests, and release notes. |
| **`_s2s-docs/`** | Product and technical docs: minimal project context, discovery brief, PRD, architecture, and decisions. |
| **`_s2s-output/`** | Ready-to-build user stories and story specifications. |
