"""Unit tests for scripts/install.py."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "scripts" / "install.py"
SPEC = importlib.util.spec_from_file_location("install", SCRIPT_PATH)
assert SPEC and SPEC.loader
install = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(install)

EXPECTED_SKILLS = {
    "s2-agent-analyst",
    "s2-agent-architect",
    "s2-agent-dev",
    "s2-agent-pm",
    "s2-agent-po",
    "s2-agent-qa",
    "s2-assistant",
    "s2-build",
    "s2-code-review",
    "s2-grill",
    "s2-profile",
    "s2-security-review",
    "s2-ship",
}


class TestInstallAndValidate(unittest.TestCase):
    def test_repo_skills_all_valid(self) -> None:
        skills_root = REPO_ROOT / "skills"
        found = {p.name for p in install.discover_skills(skills_root)}
        self.assertEqual(found, EXPECTED_SKILLS)
        self.assertEqual(install.validate_all(skills_root), [])

    def test_validate_catches_invalid_skill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "bad-skill"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text(
                "---\nname: wrong-name\ndescription: ''\n---\nNo heading here\n"
                'See "{skill-root}/scripts/missing.py".\n',
                encoding="utf-8",
            )
            errors = install.validate_skill_dir(skill_dir)
            self.assertEqual(len(errors), 4)

    def test_install_all_and_ide_layouts(self) -> None:
        skills_root = REPO_ROOT / "skills"
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            installed = install.install_skills(skills_root, target, ide="all")
            self.assertEqual(len(installed), len(EXPECTED_SKILLS) * 3)
            for ide_dir in (".agents/skills", ".cursor/skills", ".claude/skills"):
                for name in EXPECTED_SKILLS:
                    self.assertTrue((target / ide_dir / name / "SKILL.md").is_file())

    def test_install_subset_force_and_dry_run(self) -> None:
        skills_root = REPO_ROOT / "skills"
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)

            dry = install.install_skills(
                skills_root, target, ide="agents", skill_names=["s2-agent-dev"], dry_run=True
            )
            self.assertEqual(len(dry), 1)
            self.assertFalse((target / ".agents/skills/s2-agent-dev").exists())

            install.install_skills(
                skills_root, target, ide="agents", skill_names=["s2-agent-dev"]
            )
            self.assertTrue((target / ".agents/skills/s2-agent-dev/SKILL.md").is_file())

            with self.assertRaises(FileExistsError):
                install.install_skills(
                    skills_root, target, ide="agents", skill_names=["s2-agent-dev"]
                )

            install.install_skills(
                skills_root, target, ide="agents", skill_names=["s2-agent-dev"], force=True
            )
            self.assertTrue((target / ".agents/skills/s2-agent-dev/SKILL.md").is_file())

    def test_scaffold_custom_skill_validates_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest_root = Path(tmp)
            created = install.scaffold_skill(
                dest_root,
                "s2-release-notes",
                description="Generates customer-facing release notes.",
            )
            self.assertTrue(created.is_file())
            self.assertEqual(install.validate_all(dest_root), [])

            with self.assertRaises(ValueError):
                install.scaffold_skill(dest_root, "Bad Name!")


if __name__ == "__main__":
    unittest.main()
