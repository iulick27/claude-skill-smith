# claude-skill-smith

Turn a rough idea into a tested, publish-ready Claude/WorkBuddy Agent Skill.
Most skills on GitHub are prompt-only. This one ships a deterministic script
core, behavior tests, and a linter so what you publish is actually runnable.

## What it does

- Scaffolds a skill from a filled-in idea card (`scripts/new_skill.py`).
- Generates a dependency-free `scripts/main.py` core and a `tests/` file.
- Lints and scores a skill 0-100 before you push it (`scripts/lint_skill.py`).
- Gives a 12-idea starter list of deterministic skills that are not copies of
  the common prompt-only ones.

## Install

```bash
git clone https://github.com/<your-user>/claude-skill-smith.git
cp -r claude-skill-smith ~/.claude/skills/
```

## Quick start

```bash
# 1. write idea.json (see references/idea-card.md)
# 2. scaffold
python scripts/new_skill.py lossless-json-compactor --idea idea.json --out skills
# 3. implement transform() in skills/lossless-json-compactor/scripts/main.py
# 4. test + lint
python -m pytest skills/lossless-json-compactor/tests -q
python scripts/lint_skill.py skills/lossless-json-compactor
```

## Publish to GitHub

Follow `references/publish-checklist.md`. Minimum: `SKILL.md` frontmatter,
passing tests, lint score 100/100, `LICENSE`, and a README table.

## Requirements

- Python 3.10+ (standard library only for the scripts; pytest for tests)

## License

MIT
