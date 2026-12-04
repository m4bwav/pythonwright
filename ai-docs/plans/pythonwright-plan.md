# pythonwright plan

Why this shape: a plugin that restates general Python loses to the model and goes stale with each model release. What survives a new model is checks that run, Mark's environment, his house rules, library changes after the training cutoff, and lessons from real failures. Each tier below builds one of those, and the first tier decides whether the rest is worth building.

## Tier 0: evidence (gate for everything)

- Mine past agent transcripts (`~/.claude/projects/*/*.jsonl`, plus Copilot/Codex logs if present) for Python failures: tracebacks, failed `python`/`pytest`/`pip`/`uv` calls, user corrections about Python, edits that were reverted. One subagent per batch of project slugs; each writes `ai-docs/notes/evidence/<batch>.json` with its counts and examples. Never walk AppData.
- Write a stdlib script `scripts/mine.py` doing the extraction, so later refreshes repeat it cheaply; subagents run it rather than reading transcripts by hand.
- Merge into `ai-docs/notes/evidence-summary.md`: failure classes ranked by count × time lost, each tagged as checkable by a tool, environment, house rule, library version, or model knowledge.
- **Gate:** at least a few classes with repeated occurrences that a tool, an environment fact or a rule would prevent. If the evidence is thin or points somewhere unexpected, put the scope question on askwright (keep only hooks / fold into quirkwright / go on) and continue with tier 1 meanwhile, since hooks pay off in any case.

## Tier 1: checks that run

- Scripts and hooks: ruff (lint + format), a type checker (pyright or mypy, picked from what the repos already use), pytest on touched packages. Fast, quiet when clean, short output when not.
- Ship as plugin hooks scoped to the plugin; installing them user-wide waits on Mark.
- **Gate:** hooks run on Windows (PowerShell and Git Bash) and on the Mac, measured overhead per edit noted, caught at least one real class from tier 0 on a replay.

## Tier 2: environment and house rules

- `references/environment.md`: interpreters, `py` vs `python`, uv vs pip, venv layout, path and quoting traps. Point to quirkwright for host quirks it already owns rather than copying them.
- `references/house-rules.md`: stdlib-only CLIs, argument and JSON-output conventions, test layout, as found in Mark's existing `*.py` tools (read them, don't invent).
- SKILL.md stays short; references load on demand (tokenwright-skills review before the gate).
- **Gate:** tokenwright-skills reports no big always-loaded text; each rule traces to tier 0 evidence or an existing repo convention.

## Tier 3: library drift (evergreen)

- List the third-party libraries Mark's repos actually import (count by repo). For the top ones, a researcher subagent each records changes since the model's training cutoff in RESEARCH.md with primary sources.
- Make the unit evergreen (evergreen-new): evergreen.json, RESEARCH.md, CHANGELOG.md, LEARNINGS.md, verify-at-use volatile claims for version facts.
- **Gate:** every claim has a primary source and a date.

## Tier 4: learnings loop

- Wire the plugin so a Python failure in use lands in its LEARNINGS.md (evergreen-learn), and so `mine.py` can be rerun at refresh time to find new classes.

## Tier 5: prove it

- evergreen-test: trigger prompts and decoys, action cases proven by files and hook output, a no-plugin baseline.
- evergreen-worth heavy A/B on Python tasks drawn from tier 0 classes. Cut whatever does not beat the baseline.
- Brand-neutral check (`brand_neutral_guard.py scan`), README with banner, SECURITY.md.
- **Gate:** worth verdict KEEP or TRIM-then-KEEP; failing tests empty.

## Tier 6: ship

- Repo creation and visibility wait on Mark (askwright). After that: merge own PRs when checks pass, tag and release, update the installed copy, register in the evergreen catalog. Registry publishing waits on Mark.
- Then `Status: finished` in HANDOFF.md, with a note to rerun tier 5's A/B when a new model ships.
