# Role & Workflow Delegation

`s2-build` is **100% standalone, IDE-independent, and BMad-independent**. Every phase maps directly to a native `spec-to-ship` (`s2-*`) skill:

| Phase | Native `spec-to-ship` Skill | Optional External Override (if installed) |
| --- | --- | --- |
| Discovery (Greenfield / Brownfield) | `s2-agent-analyst` (`_s2s-docs/brief.md`) | — |
| PRD & Epics | `s2-agent-pm` (`_s2s-docs/prd.md`) | — |
| Architecture & ADRs | `s2-agent-architect` (`_s2s-docs/architecture.md`) | — |
| Story Slicing & Backlog | `s2-agent-po` (`_s2s-output/*.md`) | `_bmad-output/**/tickets/` |
| Profile & Templates | `s2-assistant` (`_s2s/profile.toml`) | — |
| Spec Hardening | `s2-grill` | — |
| Unit Tests & Code (TDD) | `s2-agent-dev` | `bmad-build` (only if `_bmad` is explicitly used) |
| Code Review (Diff vs. Spec) | `s2-code-review` | `bmad-code-review` (only if `_bmad` is explicitly used) |
| Security Review | `s2-security-review` | — |
| E2E & AC Verification | `s2-agent-qa` | `bmad-qa-generate-e2e-tests` (only if `_bmad` is explicitly used) |
| Ship & PR | `s2-ship` | — |

If a project does not use BMad (the default), `s2-build` runs the native skills in the middle column with zero external dependencies.
