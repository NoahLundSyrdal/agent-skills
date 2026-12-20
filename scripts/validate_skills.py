#!/usr/bin/env python3
"""Validate all skills/*/SKILL.md files and run any bundled pytest suites."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


def parse_frontmatter(text: str) -> dict[str, str] | None:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            key, val = line.split(":", 1)
            fields[key.strip()] = val.strip().strip('"').strip("'")
    return fields


def main() -> int:
    if not SKILLS_DIR.is_dir():
        print("ERROR: skills/ directory not found", file=sys.stderr)
        return 1

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        print("ERROR: no skills found under skills/", file=sys.stderr)
        return 1

    errors: list[str] = []
    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{skill_dir.name}: missing SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        if not fm:
            errors.append(f"{skill_dir.name}: missing YAML frontmatter")
            continue
        name = fm.get("name", "")
        desc = fm.get("description", "")
        if not name:
            errors.append(f"{skill_dir.name}: missing 'name' in frontmatter")
        elif name != skill_dir.name:
            errors.append(
                f"{skill_dir.name}: frontmatter name '{name}' != directory name"
            )
        if not desc:
            errors.append(f"{skill_dir.name}: missing 'description' in frontmatter")
        lines = text.splitlines()
        if len(lines) > 350:
            errors.append(
                f"{skill_dir.name}: SKILL.md is {len(lines)} lines (keep <= 350)"
            )
        print(f"OK: {skill_dir.name} ({len(lines)} lines)")

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    test_files = list(SKILLS_DIR.rglob("test_*.py"))
    if test_files:
        print(f"Running pytest on {len(test_files)} test file(s)...")
        res = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", *[str(p) for p in test_files]],
            cwd=ROOT,
        )
        if res.returncode != 0:
            return res.returncode

    print(f"Validated {len(skill_dirs)} skill(s) successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
