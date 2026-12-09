#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""Auto-detect repository tech stacks and run available CVE/CVA/secret scanners."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def plan_scanners(repo_root: Path) -> tuple[list[str], list[dict[str, object]]]:
    """Detect tech stacks and return planned scanner invocations."""
    stacks: list[str] = []
    plans: list[dict[str, object]] = []

    if (repo_root / "package.json").is_file():
        if (repo_root / "pnpm-lock.yaml").is_file():
            stacks.append("node:pnpm")
            plans.append({
                "id": "pnpm-audit",
                "category": "cve",
                "binary": "pnpm",
                "cmd": ["pnpm", "audit", "--json"],
            })
        elif (repo_root / "yarn.lock").is_file():
            stacks.append("node:yarn")
            plans.append({
                "id": "yarn-audit",
                "category": "cve",
                "binary": "yarn",
                "cmd": ["yarn", "audit", "--json"],
            })
        elif (repo_root / "package-lock.json").is_file():
            stacks.append("node:npm")
            plans.append({
                "id": "npm-audit",
                "category": "cve",
                "binary": "npm",
                "cmd": ["npm", "audit", "--json"],
            })
        else:
            stacks.append("node:no-lockfile")

    if (repo_root / "Cargo.toml").is_file():
        stacks.append("rust")
        plans.append({
            "id": "cargo-audit",
            "category": "cve",
            "binary": "cargo-audit",
            "cmd": ["cargo", "audit", "--json"],
        })

    if (repo_root / "pyproject.toml").is_file() or (repo_root / "requirements.txt").is_file():
        stacks.append("python")
        plans.append({
            "id": "pip-audit",
            "category": "cve",
            "binary": "pip-audit",
            "cmd": ["pip-audit", "-f", "json"],
        })

    if (repo_root / "go.mod").is_file():
        stacks.append("go")
        plans.append({
            "id": "govulncheck",
            "category": "cve",
            "binary": "govulncheck",
            "cmd": ["govulncheck", "-json", "./..."],
        })

    # Optional cross-stack CVA / secret / SAST scanners
    for sid, category, binary, cmd in (
        ("osv-scanner", "cve", "osv-scanner", ["osv-scanner", "--format", "json", "-r", "."]),
        ("gitleaks", "secrets", "gitleaks", ["gitleaks", "detect", "--source", ".", "--no-banner", "-f", "json", "-r", "-"]),
        ("trivy", "cve+secrets", "trivy", ["trivy", "fs", "--format", "json", "--scanners", "vuln,secret", "."]),
        ("semgrep", "sast", "semgrep", ["semgrep", "--json", "--config", "auto", "."]),
    ):
        if shutil.which(binary) is not None:
            plans.append({"id": sid, "category": category, "binary": binary, "cmd": cmd})

    return stacks, plans


def run_plan(repo_root: Path, plan: dict[str, object], timeout: int) -> dict[str, object]:
    """Execute one scanner plan safely and return structured result."""
    binary = str(plan["binary"])
    cmd = list(plan["cmd"])  # type: ignore[arg-type]
    if shutil.which(binary) is None:
        return {
            "id": plan["id"],
            "category": plan["category"],
            "available": False,
            "exit_code": None,
            "summary": f"{binary} not installed on PATH; skipped.",
        }

    try:
        proc = subprocess.run(
            cmd,
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        stdout = proc.stdout.strip()
        stderr = proc.stderr.strip()
        # Cap output size so agent context stays lean
        max_chars = 12000
        if len(stdout) > max_chars:
            stdout = stdout[:max_chars] + "\n... [truncated]"
        return {
            "id": plan["id"],
            "category": plan["category"],
            "available": True,
            "cmd": " ".join(cmd),
            "exit_code": proc.returncode,
            "stdout": stdout,
            "stderr": stderr[:2000] if stderr else "",
        }
    except subprocess.TimeoutExpired:
        return {
            "id": plan["id"],
            "category": plan["category"],
            "available": True,
            "cmd": " ".join(cmd),
            "exit_code": -1,
            "summary": f"Timed out after {timeout}s.",
        }
    except OSError as exc:
        return {
            "id": plan["id"],
            "category": plan["category"],
            "available": False,
            "exit_code": None,
            "summary": f"Failed to run {binary}: {exc}",
        }


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-detect stack and run security scanners.")
    parser.add_argument("--repo-root", default=".", help="Path to repository root.")
    parser.add_argument("--dry-run", action="store_true", help="List detected stacks and scanners without running.")
    parser.add_argument("--timeout", type=int, default=120, help="Per-scanner timeout in seconds.")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    if not repo_root.is_dir():
        print(json.dumps({"error": f"Repository root not found: {repo_root}"}))
        return 1

    stacks, plans = plan_scanners(repo_root)
    if args.dry_run:
        for p in plans:
            p["available"] = shutil.which(str(p["binary"])) is not None
        print(json.dumps({"repo_root": str(repo_root), "stacks": stacks, "planned_scanners": plans}, indent=2))
        return 0

    results = [run_plan(repo_root, p, args.timeout) for p in plans]
    print(json.dumps({"repo_root": str(repo_root), "stacks": stacks, "results": results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
