# pythonwright handoff

Status: in progress (tier 0 done, tier 1 next)

Updated 2026-12-03.

Done: `scripts/mine.py` written and run over all 5,179 transcripts (33,544 Python calls, 3,310 failures, ~15 s). Two classifier subagents wrote `ai-docs/notes/evidence/hooks-exits.json` and `tracebacks.json`. Merged ranking and gate verdict: `ai-docs/notes/evidence-summary.md`. Gate passes, with a surprise: the biggest preventable classes are shell/environment (cp1252, `python -c` quoting, wrong interpreter, msys paths), which overlap quirkwright; lint/type tools catch little.

Next: (1) put the scope question on an askwright page (build pythonwright on the env map + habit rules, or fold env rows into quirkwright) and record the set here; (2) meanwhile tier 1, re-aimed at runtime guards (PYTHONUTF8, `-c` quote/length check, interpreter routing) plus ruff on touched files, as plugin-scoped hooks.

Small rulings (flagged): user-correction mining dropped (empty channel); local `git init` on branch main, no remote.

Repo: local git only, 2 commits; GitHub repo waits on Mark.

Askwright sets: none yet (scope question pending, see Next).

Untested since: summary counts are subagent estimates from samples of at most 120.
