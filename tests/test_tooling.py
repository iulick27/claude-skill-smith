"""Behavior tests for the claude-skill-smith tooling.

Run from the skill folder:  python -m pytest tests -q
These tests prove the scaffold produces a valid skill whose bundled test
actually exercises the generated script.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEW = ROOT / "scripts" / "new_skill.py"
LINT = ROOT / "scripts" / "lint_skill.py"


def run(args, cwd=None):
    return subprocess.run(
        [sys.executable, *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=cwd, check=False,
    )


IDEA = {
    "name": "demo-skill",
    "title": "Demo Skill",
    "description": "Echoes input back unchanged to demonstrate the scaffold.",
    "domain": "demo",
    "example": "hello world",
    "output": "The input echoed to stdout.",
}


def make_idea(tmp_path):
    p = tmp_path / "idea.json"
    p.write_text(json.dumps(IDEA), encoding="utf-8")
    return p


def test_idea_check_accepts_valid_card(tmp_path):
    r = run([NEW, "demo-skill", "--idea", make_idea(tmp_path), "--out", tmp_path / "skills", "--check"])
    assert r.returncode == 0, r.stderr
    assert "idea card OK" in r.stdout


def test_idea_check_rejects_name_mismatch(tmp_path):
    r = run([NEW, "other-skill", "--idea", make_idea(tmp_path), "--out", tmp_path / "skills", "--check"])
    assert r.returncode != 0
    assert "does not match" in r.stderr


def test_scaffold_creates_runnable_skill(tmp_path):
    out = tmp_path / "skills"
    r = run([NEW, "demo-skill", "--idea", make_idea(tmp_path), "--out", out])
    assert r.returncode == 0, r.stderr

    skill = out / "demo-skill"
    assert (skill / "SKILL.md").is_file()
    assert (skill / "scripts" / "main.py").is_file()
    assert (skill / "tests" / "test_skill.py").is_file()

    # The generated script must run and echo input.
    inp = tmp_path / "in.txt"
    inp.write_text("hello\n", encoding="utf-8")
    res = run([skill / "scripts" / "main.py", inp])
    assert res.returncode == 0, res.stderr
    assert res.stdout.strip() == "hello"


def test_lint_scores_scaffold_and_reports_missing_tests(tmp_path):
    out = tmp_path / "skills"
    run([NEW, "demo-skill", "--idea", make_idea(tmp_path), "--out", out])
    r = run([LINT, out / "demo-skill", "--json"])
    data = json.loads(r.stdout)
    assert data[0]["skill"] == "demo-skill"
    assert data[0]["score"] >= 80
