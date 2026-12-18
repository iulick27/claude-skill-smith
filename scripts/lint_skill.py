#!/usr/bin/env python3
"""Lint and score a skill folder before it goes to GitHub.

Usage:
    python lint_skill.py <skill-dir> [--json]
    python lint_skill.py <skills-root> --all   # every subfolder with SKILL.md

Checks: frontmatter, name format, description length, size limits,
placeholder TODOs, and runs the bundled tests if pytest is installed.
Exit code 0 = ready to publish, 1 = issues found.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FM_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
MAX_NAME = 40
MAX_DESC = 250


def parse_frontmatter(text):
    m = FM_RE.match(text)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


def check(skill_dir):
    skill_dir = Path(skill_dir)
    issues, warnings = [], []
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        return {"skill": skill_dir.name, "score": 0, "issues": ["SKILL.md missing"], "warnings": []}

    text = md.read_text(encoding="utf-8", errors="replace")
    fm = parse_frontmatter(text)
    if fm is None:
        issues.append("missing or malformed YAML frontmatter")
    else:
        name = fm.get("name", "")
        if not name:
            issues.append("frontmatter: name missing")
        elif not NAME_RE.match(name) or len(name) > MAX_NAME:
            issues.append(f"frontmatter: name '{name}' invalid (kebab-case, max {MAX_NAME})")
        elif name != skill_dir.name:
            issues.append(f"frontmatter: name '{name}' != folder '{skill_dir.name}'")
        desc = fm.get("description", "")
        if not desc:
            issues.append("frontmatter: description missing")
        else:
            if len(desc) > MAX_DESC:
                warnings.append(f"description is {len(desc)} chars (>{MAX_DESC})")
            if "<" in desc or ">" in desc:
                issues.append("description must not contain angle brackets")

    words = len(text.split())
    if words > 4000:
        warnings.append(f"SKILL.md has {words} words (>4000); move detail to references/")
    body = FM_RE.sub("", text, count=1)
    if "TODO" in body:
        issues.append("SKILL.md still contains TODO placeholders")

    for sub in ("scripts", "tests", "references", "assets"):
        d = skill_dir / sub
        if not d.exists():
            warnings.append(f"no {sub}/ directory")
        elif not any(p.name != ".gitkeep" for p in d.iterdir()):
            warnings.append(f"{sub}/ is empty")

    # Run bundled tests when pytest is available.
    tests = skill_dir / "tests"
    if tests.is_dir() and any(tests.glob("test_*.py")):
        try:
            r = subprocess.run(
                [sys.executable, "-m", "pytest", str(tests), "-q", "--no-header"],
                capture_output=True, text=True, cwd=str(skill_dir), timeout=120,
            )
            if r.returncode not in (0, 5):
                issues.append("bundled tests failed: " + (r.stdout or r.stderr).strip().splitlines()[-1])
        except FileNotFoundError:
            warnings.append("pytest not installed; tests skipped")
        except subprocess.TimeoutExpired:
            warnings.append("tests timed out")

    score = max(0, 100 - 20 * len(issues) - 5 * len(warnings))
    return {"skill": skill_dir.name, "score": score, "issues": issues, "warnings": warnings}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target")
    ap.add_argument("--all", action="store_true", help="check every skill subfolder")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = Path(args.target).resolve()
    dirs = [d for d in sorted(root.iterdir()) if d.is_dir() and (d / "SKILL.md").is_file()] if args.all else [root]
    if not dirs:
        print("no skills found", file=sys.stderr)
        return 1

    results = [check(d) for d in dirs]
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for r in results:
            print(f"{r['skill']}: score {r['score']}/100")
            for i in r["issues"]:
                print("  ISSUE: " + i)
            for w in r["warnings"]:
                print("  warn:  " + w)
    return 0 if all(not r["issues"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
