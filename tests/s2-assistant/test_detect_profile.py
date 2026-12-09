"""Unit tests for s2-assistant detect_profile.py."""

from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

SCRIPT_PATH = (
    Path(__file__).resolve().parents[2]
    / "skills"
    / "s2-assistant"
    / "scripts"
    / "detect_profile.py"
)
SPEC = importlib.util.spec_from_file_location("detect_profile", SCRIPT_PATH)
assert SPEC and SPEC.loader
detect_profile = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(detect_profile)


class TestDetectProfile(unittest.TestCase):
    def test_detects_pnpm_node_stack(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                '{"scripts": {"test": "vitest", "lint": "eslint ."}}',
                encoding="utf-8",
            )
            (root / "pnpm-lock.yaml").write_text("", encoding="utf-8")

            stacks, cmds = detect_profile.detect_stacks_and_commands(root)
            self.assertIn("node:pnpm", stacks)
            self.assertEqual(cmds["unit_test"], "pnpm test")
            self.assertEqual(cmds["lint"], "pnpm lint")

    def test_detects_rust_and_python_uv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Cargo.toml").write_text("[package]\nname='demo'\n", encoding="utf-8")
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (root / "uv.lock").write_text("", encoding="utf-8")

            stacks, cmds = detect_profile.detect_stacks_and_commands(root)
            self.assertIn("rust", stacks)
            self.assertIn("python:uv", stacks)
            self.assertEqual(cmds["unit_test"], "cargo test")

    def test_greenfield_empty_repo_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stacks, cmds = detect_profile.detect_stacks_and_commands(root)
            paths = detect_profile.detect_paths(root)
            self.assertEqual(stacks, [])
            self.assertEqual(cmds, {})
            self.assertEqual(paths["story_locations"], ["_s2s-output"])
            self.assertEqual(paths["pr_template_path"], "_s2s/templates/pr.md")
            self.assertEqual(paths["docs_dir"], "_s2s-docs")
            self.assertEqual(paths["implement_dir"], "_s2s-output")
            self.assertFalse(paths["bmad_present"])

    def test_detects_s2s_output_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "_s2s-output").mkdir(parents=True)
            paths = detect_profile.detect_paths(root)
            self.assertEqual(paths["story_locations"], ["_s2s-output"])

    def test_detect_git_remote_providers(self) -> None:
        cases = [
            ("https://github.com/org/repo.git", "github"),
            ("https://dev.azure.com/org/proj/_git/repo", "azure_devops"),
            ("https://gitlab.com/org/repo.git", "gitlab"),
            ("git@bitbucket.org:org/repo.git", "bitbucket"),
            ("https://git.internal.example/repo.git", "custom"),
        ]
        for url, expected in cases:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                subprocess.run(["git", "-C", str(root), "init"], capture_output=True, check=True)
                subprocess.run(
                    ["git", "-C", str(root), "remote", "add", "origin", url],
                    capture_output=True,
                    check=True,
                )
                remote = detect_profile.detect_git_remote(root)
                self.assertEqual(remote["remote_url"], url)
                self.assertEqual(remote["pr_provider"], expected)

    def test_profile_template_renders_valid_toml(self) -> None:
        tmpl_path = (
            Path(__file__).resolve().parents[2]
            / "skills"
            / "s2-assistant"
            / "assets"
            / "profile.toml.tmpl"
        )
        rendered = tmpl_path.read_text(encoding="utf-8").format(
            default_branch="main",
            story_id="{story_id}",
            slug="{slug}",
            story_locations='["_s2s-output"]',
            changelog_path="CHANGELOG.md",
            pr_provider="github",
            pr_transport="cli",
            pr_template_path="_s2s/templates/pr.md",
            work_item_provider="jira",
            work_item_transport="mcp",
            unit_test_cmd="pytest",
            e2e_test_cmd="",
            lint_cmd="",
            typecheck_cmd="",
        )
        parsed = tomllib.loads(rendered)
        self.assertEqual(parsed["pr"]["provider"], "github")
        self.assertEqual(parsed["work_items"]["provider"], "jira")
        self.assertEqual(parsed["work_items"]["transport"], "mcp")
        self.assertEqual(parsed["guidelines"]["dir"], "_s2s-docs/guidelines")


if __name__ == "__main__":
    unittest.main()
