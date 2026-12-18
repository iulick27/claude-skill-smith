# Publish checklist — from local folder to GitHub

Run through this list before pushing a skill to GitHub. A skill that fails
any item is not ready for a portfolio.

## 1. Structure

```
<skill-name>/
├── SKILL.md              # required, frontmatter + imperative instructions
├── scripts/              # the deterministic core (main.py + helpers)
├── tests/                # pytest tests that fail without the script
├── references/           # optional deep docs, loaded only when needed
├── assets/               # optional templates / sample files
└── README.md             # optional, for the repo landing page
```

## 2. SKILL.md frontmatter

- `name` equals the folder name, kebab-case, ≤ 40 chars.
- `description` is one sentence that says what it does **and when to use it**,
  ≤ 250 chars, no `<` or `>`.
- No `TODO` left in the file.

## 3. Commands that must pass locally

```bash
python scripts/lint_skill.py <skill-name>          # score must be 100/100
python -m pytest <skill-name>/tests -q             # all tests pass
python <skill-creator>/scripts/package_skill.py <skill-name> ./dist
```

## 4. Repository layout for GitHub

Put skills under `skills/<skill-name>/` and add a root `README.md` with a
table: skill name, one-line description, install command. Add a `LICENSE`
(MIT is the least friction) and a short `CONTRIBUTING.md` that says how to
run the linter.

## 5. README template

```markdown
# <repo-name>

One-line pitch: what this collection of skills lets Claude do that it could
not do before.

## Skills

| Skill | What it does | Try it |
|---|---|---|
| `lossless-json-compactor` | Shrinks JSON without losing data | `python scripts/main.py in.json -o out.json` |

## Install

    git clone https://github.com/<user>/<repo>.git
    cp -r <repo>/skills/* ~/.claude/skills/

## Requirements

- Python 3.10+
- (anything else the scripts need)
```

## 6. Before you push

- [ ] No secrets, tokens, API keys, or local absolute paths in any file.
- [ ] `LICENSE` present.
- [ ] Every skill has at least one test that would fail if the core script
      were deleted.
- [ ] README examples were run, not typed from memory.
- [ ] Tag the first release (`v0.1.0`) so the portfolio link looks finished.
