"""Unit tests for s2-assistant detect_profile.py."""

from __future__ import annotations

import importlib.util
import tempfile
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


if __name__ == "__main__":
    unittest.main()
