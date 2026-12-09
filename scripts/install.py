#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""Validate, scaffold, and install spec-to-ship (s2-*) skills into any repository."""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

IDE_SKILL_DIRS: dict[str, tuple[str, ...]] = {
    "agents": (".agents/skills",),
    "cursor": (".cursor/skills",),
    "claude": (".claude/skills",),
    "all": (".agents/skills", ".cursor/skills", ".claude/skills"),
}

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)
SKILL_REF_RE = re.compile(r'\{skill-root\}/([A-Za-z0-9_./-]+)')


SKILL_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def scaffold_skill(
    dest_root: Path,
    skill_name: str,
    description: str | None = None,
    force: bool = False,
) -> Path:
    """Create a new SKILL.md template under dest_root/<skill_name>/SKILL.md."""
    if not SKILL_NAME_RE.match(skill_name):
        raise ValueError(
            f"Invalid skill name {skill_name!r}: use lowercase letters, digits, and hyphens."
        )
    skill_dir = dest_root / skill_name
    skill_md = skill_dir / "SKILL.md"
    if skill_dir.exists():
        if not force:
            raise FileExistsError(
                f"Skill directory already exists (use --force to overwrite): {skill_dir}"
            )
        shutil.rmtree(skill_dir)

    title = " ".join(part.capitalize() for part in skill_name.split("-"))
    desc = (
        description.strip()
        if description and description.strip()
        else f"Custom skill for {title}. Describe when an agent should trigger this skill."
    )
    safe_desc = desc.replace("'", "''")
    content = (
        f"---\n"
        f"name: {skill_name}\n"
        f"description: '{safe_desc}'\n"
        f"---\n"
        f"# {title}\n\n"
        f"Describe the purpose and scope of `{skill_name}`.\n\n"
        f"## Workflow\n\n"
        f"1. **Gather context:** Check `_s2s/profile.toml` (if missing, ask the user to run `s2-assistant` first) and inspect relevant files.\n"
        f"2. **Execute:** Perform the core task and verify outputs.\n\n"
        f"## Done Criteria\n\n"
        f"- Output is verified and ready for the next step.\n"
    )
    skill_dir.mkdir(parents=True, exist_ok=True)
    skill_md.write_text(content, encoding="utf-8")
    return skill_md


def repo_root_from_script() -> Path:
    """Return the spec-to-ship repository root."""
    return Path(__file__).resolve().parent.parent


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Extract simple key-value YAML frontmatter and body from a SKILL.md."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError("Missing or malformed YAML frontmatter (--- ... ---)")

    raw_meta, body = match.group(1), match.group(2)
    meta: dict[str, str] = {}
    for line in raw_meta.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            raise ValueError(f"Invalid frontmatter line: {line}")
        key, val = stripped.split(":", 1)
        val = val.strip()
        if (val.startswith("'") and val.endswith("'")) or (
            val.startswith('"') and val.endswith('"')
        ):
            val = val[1:-1]
        meta[key.strip()] = val
    return meta, body


def discover_skills(skills_root: Path) -> list[Path]:
    """Return sorted skill directories under skills_root."""
    if not skills_root.is_dir():
        return []
    return sorted(
        p for p in skills_root.iterdir() if p.is_dir() and not p.name.startswith(".")
    )


def validate_skill_dir(skill_dir: Path) -> list[str]:
    """Validate a single skill directory and return a list of error strings."""
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"{skill_dir.name}: missing SKILL.md"]

    try:
        content = skill_md.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(content)
    except (OSError, ValueError) as exc:
        return [f"{skill_dir.name}: {exc}"]

    name = meta.get("name", "").strip()
    description = meta.get("description", "").strip()
    if not name:
        errors.append(f"{skill_dir.name}: frontmatter 'name' is missing or empty")
    elif name != skill_dir.name:
        errors.append(
            f"{skill_dir.name}: frontmatter 'name' ({name!r}) does not match directory name"
        )
    if not description:
        errors.append(f"{skill_dir.name}: frontmatter 'description' is missing or empty")

    if not re.search(r"^#\s+\S", body, re.MULTILINE):
        errors.append(f"{skill_dir.name}: missing top-level '# ' markdown heading")

    for rel_ref in SKILL_REF_RE.findall(body):
        target = skill_dir / rel_ref
        if not target.exists():
            errors.append(f"{skill_dir.name}: broken {{skill-root}} reference: {rel_ref}")

    return errors


def validate_all(skills_root: Path) -> list[str]:
    """Validate all skills under skills_root and return all errors."""
    skill_dirs = discover_skills(skills_root)
    if not skill_dirs:
        return [f"No skill directories found in {skills_root}"]
    errors: list[str] = []
    for skill_dir in skill_dirs:
        errors.extend(validate_skill_dir(skill_dir))
    return errors


def install_skills(
    skills_root: Path,
    target_repo: Path,
    ide: str = "agents",
    skill_names: list[str] | None = None,
    force: bool = False,
    symlink: bool = False,
    dry_run: bool = False,
) -> list[Path]:
    """Install selected (or all) skills into target_repo for the chosen IDE layout."""
    if ide not in IDE_SKILL_DIRS:
        raise ValueError(f"Unsupported --ide {ide!r}. Choose from: {', '.join(IDE_SKILL_DIRS)}")

    available = {p.name: p for p in discover_skills(skills_root)}
    if skill_names:
        missing = [name for name in skill_names if name not in available]
        if missing:
            raise ValueError(f"Unknown skill(s): {', '.join(missing)}")
        selected = [available[name] for name in skill_names]
    else:
        selected = list(available.values())

    installed_paths: list[Path] = []
    for rel_dir in IDE_SKILL_DIRS[ide]:
        dest_root = target_repo / rel_dir
        if not dry_run:
            dest_root.mkdir(parents=True, exist_ok=True)
        for src in selected:
            dest = dest_root / src.name
            if dest.exists() or dest.is_symlink():
                if not force:
                    raise FileExistsError(
                        f"Destination already exists (use --force to overwrite): {dest}"
                    )
                if not dry_run:
                    if dest.is_symlink() or dest.is_file():
                        dest.unlink()
                    else:
                        shutil.rmtree(dest)
            if not dry_run:
                if symlink:
                    dest.symlink_to(src.resolve(), target_is_directory=True)
                else:
                    shutil.copytree(
                        src,
                        dest,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
                    )
            installed_paths.append(dest)

    return installed_paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate and install spec-to-ship (s2-*) skills into a repository."
    )
    parser.add_argument(
        "--target",
        help="Target repository path where skills will be installed.",
    )
    parser.add_argument(
        "--ide",
        choices=sorted(IDE_SKILL_DIRS),
        default="agents",
        help="Skill directory convention: agents (.agents/skills), cursor, claude, or all.",
    )
    parser.add_argument(
        "--skill",
        action="append",
        dest="skills",
        help="Install specific skill(s) (repeatable). Defaults to all skills.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing skill directories in target repo.",
    )
    parser.add_argument(
        "--symlink",
        action="store_true",
        help="Symlink skill directories instead of copying them.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned actions without modifying the filesystem.",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate all skills in this package and exit.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available skills in this package and exit.",
    )
    parser.add_argument(
        "--new-skill",
        metavar="NAME",
        help="Scaffold a new custom skill directory with a valid SKILL.md template.",
    )
    parser.add_argument(
        "--description",
        help="Optional description when scaffolding a skill with --new-skill.",
    )
    args = parser.parse_args(argv)

    skills_root = repo_root_from_script() / "skills"

    if args.new_skill:
        if args.target:
            target_repo = Path(args.target).resolve()
            if not target_repo.is_dir():
                print(f"ERROR: Target directory not found: {target_repo}", file=sys.stderr)
                return 1
            dest_roots = [target_repo / rel for rel in IDE_SKILL_DIRS[args.ide]]
        else:
            dest_roots = [skills_root]
        try:
            for dest_root in dest_roots:
                created = scaffold_skill(
                    dest_root=dest_root,
                    skill_name=args.new_skill,
                    description=args.description,
                    force=args.force,
                )
                print(f"Created: {created}")
        except (ValueError, FileExistsError, OSError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        return 0

    if args.list:
        for skill_dir in discover_skills(skills_root):
            print(skill_dir.name)
        return 0

    if args.validate:
        errors = validate_all(skills_root)
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        count = len(discover_skills(skills_root))
        print(f"OK: validated {count} skills.")
        return 0

    if not args.target:
        parser.error("--target is required unless --validate or --list is passed.")

    target_repo = Path(args.target).resolve()
    if not target_repo.is_dir():
        print(f"ERROR: Target directory not found: {target_repo}", file=sys.stderr)
        return 1

    try:
        paths = install_skills(
            skills_root=skills_root,
            target_repo=target_repo,
            ide=args.ide,
            skill_names=args.skills,
            force=args.force,
            symlink=args.symlink,
            dry_run=args.dry_run,
        )
    except (ValueError, FileExistsError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    prefix = "[dry-run] " if args.dry_run else ""
    for path in paths:
        print(f"{prefix}Installed: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
