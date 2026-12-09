"""Unit tests for s2-security-review detect_and_scan.py."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = (
    Path(__file__).resolve().parents[2]
    / "skills"
    / "s2-security-review"
    / "scripts"
    / "detect_and_scan.py"
)
SPEC = importlib.util.spec_from_file_location("detect_and_scan", SCRIPT_PATH)
assert SPEC and SPEC.loader
detect_and_scan = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(detect_and_scan)


class TestDetectAndScan(unittest.TestCase):
    def test_plans_npm_and_cargo_scanners(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text("{}", encoding="utf-8")
            (root / "package-lock.json").write_text("{}", encoding="utf-8")
            (root / "Cargo.toml").write_text("[package]\nname='demo'\n", encoding="utf-8")

            stacks, plans = detect_and_scan.plan_scanners(root)
            ids = {p["id"] for p in plans}
            self.assertIn("node:npm", stacks)
            self.assertIn("rust", stacks)
            self.assertIn("npm-audit", ids)
            self.assertIn("cargo-audit", ids)

    def test_plans_pnpm_over_npm_when_pnpm_lock_present(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text("{}", encoding="utf-8")
            (root / "pnpm-lock.yaml").write_text("", encoding="utf-8")

            stacks, plans = detect_and_scan.plan_scanners(root)
            ids = {p["id"] for p in plans}
            self.assertEqual(stacks, ["node:pnpm"])
            self.assertIn("pnpm-audit", ids)
            self.assertNotIn("npm-audit", ids)


if __name__ == "__main__":
    unittest.main()
