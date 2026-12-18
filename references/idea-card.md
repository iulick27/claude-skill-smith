# Idea Card — turn a rough skill idea into a buildable spec

Fill this in before running `scripts/new_skill.py`. Save it as `idea.json`
next to the skill you are creating. Every field except the three required
ones is optional but strongly recommended.

```json
{
  "name": "lossless-json-compactor",
  "title": "Lossless JSON Compactor",
  "description": "Compacts JSON files without losing any data or key order, reporting exact byte savings. Use when the user wants a JSON file smaller but still semantically identical.",
  "domain": "JSON / data tooling",
  "kind": "deterministic",
  "tools": ["Bash", "Read"],
  "example": "A 2 MB API response with repeated keys and whitespace.",
  "output": "A minified file plus a report: original bytes, new bytes, % saved, and a proof the parsed JSON is equal."
}
```

## Field rules

| Field | Required | Rule |
|---|---|---|
| `name` | yes | kebab-case, max 40 chars, must equal the folder name |
| `title` | yes | 2–5 words, shown as the H1 |
| `description` | yes | one sentence, ≤ 250 chars, no angle brackets, says WHEN to use it |
| `domain` | no | short label used in the "when to use" section |
| `kind` | no | `deterministic` (default, ships `scripts/main.py`) or `reasoning` |
| `tools` | no | tool names the skill is allowed to use, e.g. `["Bash", "Read"]` |
| `example` | no | the concrete input the skill must handle |
| `output` | no | the exact output contract, written as a checklist item |

## Quality bar for a "standout" skill

1. **One job.** If the description needs "and" twice, split it.
2. **A deterministic core.** Even reasoning skills should ship one script
   that does the boring part, so results are reproducible.
3. **A falsifiable output contract.** "Returns a JSON report with fields
   `original_bytes`, `new_bytes`, `saved_pct`, `equal`" beats "returns a summary".
4. **A test that fails without the script.** If the test passes on the
   scaffold, it is not testing anything.
5. **A README example a stranger can run in 30 seconds.** Copy-pasteable
   command, real input, real output.
6. **A reason to exist.** Name the existing tool it replaces or the workflow
   it shortens. If you cannot, pick another idea.
