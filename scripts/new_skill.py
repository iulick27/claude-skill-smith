#!/usr/bin/env python3
"""Generate a real runnable skill scaffold from a filled-in idea card.

Usage:
    python new_skill.py <skill-name> --idea idea.json --out skills
    python new_skill.py <skill-name> --idea idea.json --out skills --check

idea.json fields (all optional except the three required ones):
    name         kebab-case skill name (must equal the positional argument)
    title        human title, e.g. "Lossless JSON Compactor"
    description  one-line trigger description for the YAML frontmatter
    domain       short domain label, e.g. "JSON / data tooling"
    example      concrete example input the skill should handle
    output       what the skill must produce
    kind         "deterministic" (default) or "reasoning"
    tools        list of allowed tool names, e.g. ["Bash", "Read"]
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REQUIRED = ("name", "title", "description")

TEST_TEMPLATE = '''"""Behavior tests for {name}.

Run from the skill folder:  python -m pytest tests -q
The tests check the contract the skill promises, not implementation details.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "main.py"


def run(args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True, text=True, encoding="utf-8", check=False,
    )


def test_help_is_available():
    r = run(["--help"])
    assert r.returncode == 0, r.stderr


def test_example_input_roundtrip(tmp_path):
    # Replace with the concrete example from your idea card.
    src = tmp_path / "input.txt"
    src.write_text("hello\\n", encoding="utf-8")
    out = tmp_path / "output.txt"
    r = run([str(src), "-o", str(out)])
    assert r.returncode == 0, r.stderr
    assert out.exists()
    # Assert the promised output shape here.
'''

MAIN_TEMPLATE = '''#!/usr/bin/env python3
"""Deterministic core for the {name} skill.

This script is the contract the skill promises. Keep it dependency-free so it
runs anywhere, and replace the TODO block with the real transformation.
"""
import argparse
import json
import sys
from pathlib import Path

DESCRIPTION = __DESCRIPTION__


def transform(data, options):
    """Apply the skill's promised transformation and return the result."""
    # TODO: implement the real transformation from the idea card.
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    parser.add_argument("input", nargs="?", help="input file (stdin when omitted)")
    parser.add_argument("-o", "--output", help="output file (stdout when omitted)")
    parser.add_argument("--json", action="store_true", help="emit a JSON report")
    args = parser.parse_args(argv)

    raw = Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()
    result = transform(raw, {"json": args.json})

    if args.output:
        Path(args.output).write_text(result, encoding="utf-8")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def load_idea(path):
    p = Path(path)
    if not p.is_file():
        fail(f"idea card not found: {p}")
    try:
        idea = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"idea card is not valid JSON: {exc}")
    missing = [k for k in REQUIRED if not idea.get(k)]
    if missing:
        fail("idea card missing required fields: " + ", ".join(missing))
    return idea


def render_skill_md(idea):
    name = idea["name"]
    title = idea["title"]
    desc = idea["description"]
    domain = idea.get("domain", "general")
    example = idea.get("example", "(add the concrete example this skill must handle)")
    output = idea.get("output", "(describe the exact output the skill must produce)")
    kind = idea.get("kind", "deterministic")
    tools = idea.get("tools") or ["Bash", "Read"]
    tool_line = ", ".join(tools)

    body = f"""---
name: {name}
description: {desc}
---

# {title}

## Overview

{desc}

Use this skill when the user asks for a result in the domain **{domain}** that
matches the example below. The skill is {kind}: its deterministic core lives in
`scripts/main.py`, so the same input always produces the same output.

## When to use it

- The user's request resembles the example under "Example".
- The user wants the output described under "Output contract".
- Do not use it for unrelated requests.

## Workflow

1. Confirm the request matches the example; if it is ambiguous, ask one short
   clarifying question instead of guessing.
2. Run the deterministic core:
   `python scripts/main.py <input> -o <output>`
   (use `--json` when a machine-readable report is wanted).
3. Verify the result against the output contract.
4. Report what was produced and where it was written.

## Example

Input:
{example}

## Output contract

{output}

## Verification checklist

- [ ] Output matches the output contract.
- [ ] `python -m pytest tests -q` passes.
- [ ] No file outside the requested output path was modified.
"""
    return body


def write_file(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  wrote {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("name", help="kebab-case skill name")
    ap.add_argument("--idea", required=True, help="path to idea card JSON")
    ap.add_argument("--out", default="skills", help="output directory (default: skills)")
    ap.add_argument("--check", action="store_true", help="validate the idea card and exit")
    args = ap.parse_args()

    if not NAME_RE.match(args.name) or len(args.name) > 40:
        fail(f"invalid skill name '{args.name}' (kebab-case, max 40 chars)")

    idea = load_idea(args.idea)
    if idea["name"] != args.name:
        fail(f"idea name '{idea['name']}' does not match argument '{args.name}'")

    if args.check:
        print(f"idea card OK: {args.name} ({idea.get('kind', 'deterministic')})")
        return 0

    root = Path(args.out) / args.name
    if root.exists():
        fail(f"skill already exists: {root}")

    print(f"Building skill '{args.name}' in {root}")
    write_file(root / "SKILL.md", render_skill_md(idea))
    main_src = MAIN_TEMPLATE.replace("__DESCRIPTION__", repr(idea["description"]))
    write_file(root / "scripts" / "main.py", main_src)
    write_file(root / "tests" / "test_skill.py", TEST_TEMPLATE.format(name=args.name))
    write_file(root / "assets" / ".gitkeep", "")
    write_file(root / "references" / "idea-card.json", json.dumps(idea, indent=2, ensure_ascii=False) + "\n")
    print("Done. Next: fill scripts/main.py, then run pytest and package_skill.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
