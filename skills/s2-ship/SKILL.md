---
name: s2-ship
description: 'Packages and delivers verified changes: updates the changelog, commits, pushes the branch, and opens a pull request to the default branch using `_s2s/profile.toml` templates. Use when the user says "ship", "ship changes", "commit and raise pr", or at the release step of `s2-build`.'
---
# S2 Ship

Package verified story work into a clean commit, updated changelog, pushed branch, and pull request targeting the repository's default branch.

## Preconditions

Before shipping, confirm:
- `{repo-root}/_s2s/profile.toml` is loaded (if missing, stop and ask the user to run `s2-assistant` first).
- Unit tests, code review, security review, and E2E verification have passed (or any waived check is explicitly noted).
- Current branch is not the default branch; if it is, create the story branch first using `branch_pattern` from `_s2s/profile.toml` (default: `feat/{story_id}-{slug}`).

## Workflow

1. **Load profile & templates:** Read `_s2s/profile.toml` (otherwise detect `default_branch` via `git symbolic-ref refs/remotes/origin/HEAD` or `main`). Load `_s2s/templates/changelog.md` and `_s2s/templates/pr.md` when present.
2. **Update changelog:** If `changelog.enabled` is true, add a concise entry under `changelog.section` (default `Unreleased`) in `changelog.path` (`CHANGELOG.md`) matching the repository's existing format or `_s2s/templates/changelog.md`. Create the file from the template only if `changelog.enabled` is true and the file does not exist yet.
3. **Review diff & stage:** Run `git status` and `git diff --stat`. Never stage secrets, `.env` files, or unrelated scratch artifacts. Stage intended files and commit with a clear message matching `commit_style` (`conventional`: `<type>(<scope>): <summary>`).
4. **Push & create PR:**
   - Push the branch with `git push -u origin HEAD`.
   - Build the PR title and body from `_s2s/templates/pr.md` (filling Summary, Story/Spec link, Verification checklist, and Security/Risk notes).
   - If `gh` CLI is available and authenticated (`gh auth status`), run `gh pr create --base <default_branch> --title "<title>" --body-file <body-file>` (adding `--draft` if `pr.draft = true`) and return the PR URL.
   - If `gh` is unavailable or unauthenticated, print the exact `gh pr create` command and prepared PR body so the user can open it in one step.
