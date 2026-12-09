---
name: s2-grill
description: 'Relentlessly interviews the user on a story, spec, or design tree to resolve ambiguities and record settled decisions before coding. Use when the user says "grill", "grill this spec", "grill me", or during the spec-hardening gate of `s2-build`.'
---
# S2 Grill

Stress-test a story, spec, or design until every dependency and edge case is settled and recorded in the spec, so implementation proceeds without guesswork. Adapted from `mattpocock/skills@grilling` for story-driven development.

## Method

Map the problem as a **design tree**: every decision branches into the decisions that hang off it. Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled — the questions you can ask now without guessing at answers you have not heard yet.

1. **Mine facts first:** Finding facts is your job, not the user's. Before asking anything, inspect `{repo-root}/_s2s/profile.toml` (if missing, stop and ask the user to run `s2-assistant` first), the story, spec file, and relevant codebase files (or dispatch a read-only subagent if supported) to settle every question that the repo already answers.
2. **Ask the frontier in rounds:** Number each question, explain the trade-off briefly, and give your recommended answer worded so "yes" accepts it. Wait for the user's answers before computing the next frontier.

```text
❓ **Q1** - **<question title>**: <question body and options>

➡️ Recommended: <recommended answer>
```

3. **Persist decisions to the spec:** Once the frontier is empty and the user confirms shared understanding, update the target spec file (if one exists): record each settled decision and why alternatives lost under `Decisions Resolved`, tighten Acceptance Criteria so every item is testable, and update its status from `Draft` to `Approved`.
4. **Done condition:** Every branch of the design tree is visited, nothing is silently assumed, and the spec file reflects the final agreement.
