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
   - Build the PR title and body from `_s2s/templates/pr.md` (filling Summary, Story/Spec link or External Work Item ID/URL, Verification checklist, and Security/Risk notes).
   - Select the PR mechanism from `[pr].provider` (`auto`, `github`, `azure_devops`, `gitlab`, `bitbucket`, `custom`, `manual`) and `[pr].transport` (`auto`, `cli`, `mcp`, `manual`):
     - **MCP (`transport = "mcp"`, or `auto` when `[pr].mcp_server` is configured):** Create the PR/MR using the configured MCP server and return the PR URL.
     - **GitHub (`github` CLI):** If `gh` is authenticated (`gh auth status`), run `gh pr create --base <default_branch> --title "<title>" --body-file <body-file>` (adding `--draft` if `pr.draft = true` and `--label` for `pr.auto_labels`).
     - **Azure DevOps (`azure_devops` CLI):** If `az` is authenticated, run `az repos pr create --target-branch <default_branch> --title "<title>" --description "<body-text>"` (adding `--draft true` if `pr.draft = true`).
     - **GitLab (`gitlab` CLI):** If `glab` is authenticated, run `glab mr create --target-branch <default_branch> --title "<title>" --description "<body-text>"` (adding `--draft` if `pr.draft = true`).
     - **Bitbucket / Custom (`bitbucket`, `custom`):** Follow `[pr].custom_instructions` or use the configured MCP server/CLI.
     - **Manual / Fallback:** If the configured CLI/MCP is unavailable or unauthenticated (or `provider = "manual"`), print the exact command (if applicable) and the prepared PR title/body so the user can open it in one step.
5. **Optional external work item sync:**
   - If `[work_items].provider != "local"`, `[work_items].sync_mode == "pull_and_update"`, and the story has an `External ID`, update the work item status (`status_on_pr` or `status_on_done`) and post the PR URL comment if `comment_on_pr = true` via the configured `[work_items]` transport.
