# Tests: pythonwright

Test runs for [SKILL.md](SKILL.md). Cases live in `evals/evals.json`. A failure that taught something is a lesson in [LEARNINGS.md](LEARNINGS.md); a fix it caused is logged in [CHANGELOG.md](CHANGELOG.md) with `because: T-...`; research it triggered is in [RESEARCH.md](RESEARCH.md); counts and the failing list are in `evergreen.json` under `tests`. Rules: MAINTENANCE.md (testing section) and the plugin's `protocol/TESTING.md`.

A test passes on evidence (a tool call in the trace, a file, a marker, a log line), never on the transcript's claim that something was done.

Entry shape: `### T-YYYYMMDD-n · date · harness · env · passed/total`, then one line per failing case (`id · kind · class · what the evidence showed`), then `led to:` (L-, C-, R- ids or none). Newest first. Budget 150 lines; archive older runs to `TESTS-ARCHIVE.md`.

## Runs

### T-20261204-3 · 2026-12-04 · claude -p, sonnet · Windows 11 · 7/7
- action-1 rewritten after an independent judge ruled the old prompt a valid one-liner (rule 1 asks for a file only past one line). New prompt needs parse, filter, aggregate and a summary.json. Runner `evals/run_case.py` (the old `evals-results/run_ab.py` was gitignored and lost with its worktree).
- action-1: fired 3/3; .py 3/3 with, 3/3 without; summary.json right 3/3 both; failed calls 0.3 vs 0.7; 29 s vs 71 s; $0.29 both.
- Worth verdict: KEEP. The skill fires when it should, never on decoys, and cuts failed calls and wall time in every action and outcome case; it does not change answer correctness.
- led to: none

### T-20261204-2 · 2026-12-04 · claude -p, sonnet · Windows 11 · 6/7
- After C-20261204-2 (description reworded). Runs in `evals-results/ab4`, `ab5`.
- action-1 · action · trigger-miss (partial) · fired 3/6, .py evidence 3/6 with vs 2/6 without. Failed calls 0.0 vs 1.0 (ab4). Most one-liners in either arm succeed, so the .py-file check barely separates the arms.
- trigger-1 3/3; decoy-1, decoy-2 0/6 (the wider description did not catch the decoys).
- led to: C-20261204-2

### T-20261204-1 · 2026-12-04 · claude -p, sonnet, plugin-dir vs none · Windows 11, Git Bash + pwsh · 6/7
- Runner `evals-results/run_ab.py`, stats `evals-results/stats.py`; runs in `evals-results/ab2` (before C-20261204-1) and `ab3` (after). 3 runs per case and arm.
- trigger-1, trigger-2: fired 6/6. decoy-1, decoy-2: fired 0/6. outcome-2 (holdout): correct 3/3 both arms, 21 s vs 43 s.
- outcome-1 before the fix: out.txt correct 3/3 both arms, but 3/3 with-skill scripts crashed on cp1252 `print` first (baseline 1/3, others wrote mojibake and fixed it). After C-20261204-1: 2/3 clean first try; failed calls 1.0 vs 2.7, $0.30 vs $0.36, 35 s vs 63 s.
- action-1 · action · trigger-miss · skill fired 0/6 on "Using Python, count rows..."; .py-file evidence 0/3 with, 1/3 without. Answers right 6/6; the `python3` hook caught one stub call. Failed calls 0.3 vs 1.0.
- led to: C-20261204-1

### T-20261203-1 · 2026-12-03 · not yet run · skill · 0/0
- Suite scaffolded; no run recorded. Write the cases in `evals/evals.json` (at least two trigger prompts, two decoys, one action case with evidence, one outcome case), run the baseline without the skill, then run with it (`evergreen-test`).
- led to: none
