#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""Auto-detect repository traits for _s2s/profile.toml generation."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def detect_default_branch(repo_root: Path) -> str:
    """Detect the repository's default branch via git, falling back to main."""
    try:
        res = subprocess.run(
            ["git", "-C", str(repo_root), "symbolic-ref", "refs/remotes/origin/HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            ref = res.stdout.strip()
            return ref.removeprefix("refs/remotes/origin/")
    except OSError:
        pass

    for candidate in ("main", "master"):
        res = subprocess.run(
            ["git", "-C", str(repo_root), "rev-parse", "--verify", candidate],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0:
            return candidate
    return "main"


def detect_stacks_and_commands(repo_root: Path) -> tuple[list[str], dict[str, str]]:
    """Detect tech stacks and likely unit/e2e/lint commands."""
    stacks: list[str] = []
    commands: dict[str, str] = {}

    pkg_json = repo_root / "package.json"
    if pkg_json.is_file():
        if (repo_root / "pnpm-lock.yaml").is_file():
            pm = "pnpm"
        elif (repo_root / "yarn.lock").is_file():
            pm = "yarn"
        elif (repo_root / "bun.lockb").is_file() or (repo_root / "bun.lock").is_file():
            pm = "bun"
        else:
            pm = "npm"
        stacks.append(f"node:{pm}")
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8"))
            scripts = data.get("scripts", {}) or {}
            run_prefix = f"{pm} run " if pm == "npm" else f"{pm} "
            if "test:unit" in scripts:
                commands["unit_test"] = f"{run_prefix}test:unit"
            elif "test" in scripts:
                commands["unit_test"] = f"{pm} test" if pm in ("npm", "pnpm") else f"{pm} test"
            if "test:e2e" in scripts:
                commands["e2e_test"] = f"{run_prefix}test:e2e"
            elif "e2e" in scripts:
                commands["e2e_test"] = f"{run_prefix}e2e"
            if "lint" in scripts:
                commands["lint"] = f"{run_prefix}lint"
            if "typecheck" in scripts:
                commands["typecheck"] = f"{run_prefix}typecheck"
        except (OSError, json.JSONDecodeError):
            pass

    if (repo_root / "Cargo.toml").is_file():
        stacks.append("rust")
        commands.setdefault("unit_test", "cargo test")

    if (repo_root / "pyproject.toml").is_file() or (repo_root / "requirements.txt").is_file():
        if (repo_root / "uv.lock").is_file():
            stacks.append("python:uv")
            commands.setdefault("unit_test", "uv run pytest")
        else:
            stacks.append("python")
            commands.setdefault("unit_test", "pytest")

    if (repo_root / "go.mod").is_file():
        stacks.append("go")
        commands.setdefault("unit_test", "go test ./...")

    if (repo_root / "pom.xml").is_file() or (repo_root / "build.gradle").is_file() or (repo_root / "build.gradle.kts").is_file():
        stacks.append("java")

    return stacks, commands


def detect_paths(repo_root: Path) -> dict[str, object]:
    """Detect existing story/artifact directories, changelog, PR template, and BMad presence."""
    story_dirs = [
        p
        for p in (
            "_s2s-output",
            "implementation-artifacts",
            "docs/stories",
            "stories",
            "_bmad-output",
        )
        if (repo_root / p).exists()
    ]
    changelog = next(
        (p for p in ("CHANGELOG.md", "changelog.md") if (repo_root / p).is_file()),
        "CHANGELOG.md",
    )
    pr_template = next(
        (
            p
            for p in (
                ".github/pull_request_template.md",
                ".github/PULL_REQUEST_TEMPLATE.md",
                "_s2s/templates/pr.md",
            )
            if (repo_root / p).is_file()
        ),
        "_s2s/templates/pr.md",
    )
    bmad_present = (repo_root / "_bmad").is_dir()
    return {
        "story_locations": story_dirs or ["_s2s-output"],
        "docs_dir": "_s2s-docs",
        "implement_dir": "_s2s-output",
        "changelog_path": changelog,
        "pr_template_path": pr_template,
        "bmad_present": bmad_present,
    }


def detect_git_remote(repo_root: Path) -> dict[str, str]:
    """Detect origin remote URL and infer the PR/git hosting provider."""
    url = ""
    try:
        res = subprocess.run(
            ["git", "-C", str(repo_root), "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0:
            url = res.stdout.strip()
    except OSError:
        pass

    lowered = url.lower()
    if not lowered:
        provider = "unknown"
    elif "github.com" in lowered:
        provider = "github"
    elif "dev.azure.com" in lowered or "visualstudio.com" in lowered:
        provider = "azure_devops"
    elif "gitlab" in lowered:
        provider = "gitlab"
    elif "bitbucket" in lowered:
        provider = "bitbucket"
    else:
        provider = "custom"

    return {"remote_url": url, "pr_provider": provider}


def detect_tools() -> list[str]:
    """Return security, git, and connectivity CLIs available on PATH."""
    candidates = [
        "git",
        "gh",
        "az",
        "glab",
        "acli",
        "jira",
        "linear",
        "npm",
        "pnpm",
        "yarn",
        "cargo",
        "pip-audit",
        "govulncheck",
        "osv-scanner",
        "trivy",
        "gitleaks",
        "semgrep",
    ]
    return [tool for tool in candidates if shutil.which(tool) is not None]


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect repo traits for s2-assistant.")
    parser.add_argument("--repo-root", default=".", help="Path to repository root.")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    if not repo_root.is_dir():
        print(json.dumps({"error": f"Repository root not found: {repo_root}"}))
        return 1

    stacks, commands = detect_stacks_and_commands(repo_root)
    paths = detect_paths(repo_root)
    result = {
        "repo_root": str(repo_root),
        "default_branch": detect_default_branch(repo_root),
        "git_remote": detect_git_remote(repo_root),
        "stacks": stacks,
        "commands": commands,
        "available_tools": detect_tools(),
        **paths,
    }
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
