---
name: claude-skill-smith
description: Builds tested, publish-ready Claude/WorkBuddy Agent Skills with a deterministic script core. Use when the user wants to scaffold, lint, test, or publish a skill for GitHub, or asks for a runnable skill, not a prompt.
---

# Claude Skill Smith

## Overview

Build skills that are runnable, not just prose. Every skill produced here has
a deterministic script core (`scripts/main.py`), behavior tests that fail if
the core is removed, and a linter that scores it before it is pushed to GitHub.

## When to use it

- The user asks for a skill idea that is unusual and not a copy of existing
  prompt-only skills.
- The user wants to scaffold, lint, test, or publish a skill to GitHub.
- The user already has a skill folder and wants it checked against the
  publish checklist.

## Workflow

### 1. Pick or sharpen the idea

Ask at most one question: what input should produce what output? If the user
is unsure, propose two ideas from the table below and let them pick. Avoid
ideas that are already everywhere (summarize PDF, write blog post, commit
message helper). Prefer ideas that are **deterministic, local, and testable**.

### 2. Write the idea card

Create `idea.json` from the fields in `references/idea-card.md`. Required:
`name`, `title`, `description`. Add `domain`, `kind`, `tools`, `example`,
`output`. Check it with:

```bash
python scripts/new_skill.py <name> --idea idea.json --out skills --check
```

### 3. Scaffold the skill

```bash
python scripts/new_skill.py <name> --idea idea.json --out skills
```

This writes `SKILL.md`, `scripts/main.py`, `tests/test_skill.py`, and the
`assets/` and `references/` folders. Do not use `init_skill.py` directly for a
publish-ready skill; `new_skill.py` wraps it and adds the deterministic core
and the test.

### 4. Implement the core

Replace the placeholder `transform()` body in `scripts/main.py` with the real logic. Keep
it dependency-free (standard library only) so the skill runs on any machine.
The script must accept a file path or stdin and write to a path or stdout.

### 5. Test, lint, package

```bash
python -m pytest skills/<name>/tests -q
python scripts/lint_skill.py skills/<name>
python <skill-creator>/scripts/package_skill.py skills/<name> ./dist
```

The lint score must be 100/100 before publishing. Fix every ISSUE line; treat
warnings as signals to improve.

### 6. Publish

Follow `references/publish-checklist.md`: repo layout, README table, LICENSE,
no secrets, first tag `v0.1.0`.

## Idea starter list

Use these when the user wants candidates. Each is a deterministic,
portfolio-friendly skill that is not a copy of the common prompt-only skills.

| Skill name | What it does | Why it stands out |
|---|---|---|
| `lossless-json-compactor` | Minifies JSON, reports exact byte savings, proves the parsed result is equal | Reproducible, measurable output |
| `cron-explain` | Parses any cron expression and prints the next 10 run times in local time | Everyone uses cron, nobody explains it |
| `diff-storyteller` | Turns a git diff into a chronological narrative grouped by intent, not file | Reviewers read it in 30 seconds |
| `regex-torture` | Given a regex and a corpus, finds catastrophic backtracking and suggests a safe rewrite | Saves production outages |
| `csv-schema-guard` | Infers a column schema from a CSV and flags every row that breaks it | Data cleaning in one command |
| `prompt-token-budget` | Estimates token cost of a prompt across models and proposes cuts that keep meaning | Cost control, deterministic |
| `http-replay` | Records an API response, then replays and diffs it to catch breaking changes | Contract testing without a server |
| `svg-sprite-forge` | Merges loose SVG icons into one sprite and emits a symbol index | Front-end housekeeping |
| `changelog-from-commits` | Groups conventional commits into a changelog with semver bump suggestion | Release engineering |
| `license-audit` | Scans dependencies for license types and flags copyleft conflicts | Legal hygiene, no network needed |
| `i18n-drift` | Compares locale files and reports missing or stale keys per language | Ships with any app |
| `git-archaeologist` | Given a file and a date, finds who changed what and why from history | Onboarding tool |

Pick one, fill the idea card, and run the workflow. Do not generate more than
three candidates in a single reply.

## Resources

- `scripts/new_skill.py` — scaffold a runnable skill from an idea card.
- `scripts/lint_skill.py` — score and validate a skill before publishing.
- `references/idea-card.md` — the idea card format and quality bar.
- `references/publish-checklist.md` — GitHub publish checklist and README template.
