# House conventions for Mark's Python CLI tools

Measured 2026-12-03 by grep over 20 scripts (paths relative to the folder that holds this clone). Counts are what the code does, not what docs claim.

Sample: askwright `skills/askwright/scripts/ask.py`, `scripts/budget.py`; chainwright `chain.py`, `chain_report.py`, `chain_lanes.py`; evergreen `scripts/evergreen.py`, `evergreen_wrapup.py`, `evergreen_worth.py`; everlast `scripts/everlast.py`, `eval_summary.py`; harvestwright `hw.py`; quirkwright `qw.py`; tokenwright `tw.py`, `tidy.py`, `scripts/ab_eval.py`; focuswright `scripts/fw.py`; lifewright `scripts/lw.py`; pythonwright `scripts/mine.py`, `scripts/replay.py`, `hooks/pyguard.py`.

## Scripts

| # | Convention | Count | Examples |
|---|---|---|---|
| 1 | Standard library only (other imports are sibling scripts in the same folder) | 20/20 | tokenwright/skills/tokenwright/scripts/tw.py, pythonwright/hooks/pyguard.py |
| 2 | Module docstring at the top saying what the tool does in one line | 20/20 | focuswright/scripts/fw.py, chainwright/skills/chainwright/scripts/chain.py |
| 3 | Files opened with explicit `encoding="utf-8"` | 19/20 | everlast/scripts/everlast.py, quirkwright/skills/quirkwright/scripts/qw.py |
| 4 | `if __name__ == "__main__":` guard | 18/20 | askwright/skills/askwright/scripts/ask.py, lifewright/scripts/lw.py |
| 5 | JSON output via `json.dumps` | 18/20 | chainwright/skills/chainwright/scripts/chain.py, harvestwright/skills/harvestwright/scripts/hw.py |
| 6 | `#!/usr/bin/env python3` shebang on line 1 | 15/20 | evergreen/scripts/evergreen.py, pythonwright/scripts/mine.py |
| 7 | argparse for the CLI | 15/20 | tokenwright/skills/tokenwright-catalog/scripts/tidy.py, focuswright/scripts/fw.py |
| 8 | Subcommands via `add_subparsers` (one tool, many verbs) | 13/20 | askwright/skills/askwright/scripts/ask.py, everlast/scripts/everlast.py |
| 9 | `main()` returns an int, called as `sys.exit(main())` / `raise SystemExit(main())` | 13/20 | askwright/scripts/budget.py, pythonwright/hooks/pyguard.py |
| 10 | Opt-in `--json` flag (human text by default, JSON on request) | 13/20 | askwright/skills/askwright/scripts/ask.py, chainwright/skills/chainwright/scripts/chain.py |
| 11 | pathlib used (often mixed with `os.path`, which appears in 13/20) | 12/20 | askwright/scripts/budget.py, focuswright/scripts/fw.py |
| 12 | Diagnostics to `sys.stderr`, results to stdout | 11/20 | askwright/skills/askwright/scripts/ask.py, chainwright/skills/chainwright/scripts/chain_report.py |
| 13 | Nonzero exit codes returned explicitly for failures (`return 1/2/...`) | 10/20 | chainwright/skills/chainwright/scripts/chain.py, askwright/scripts/budget.py |
| 14 | Paths made absolute with `.resolve()` | 10/20 | askwright/skills/askwright/scripts/ask.py, askwright/scripts/budget.py |
| 15 | Minimum Python version stated (docstring "Python 3.9+"; no runtime `version_info` check) | 7/20 | quirkwright/skills/quirkwright/scripts/qw.py, tokenwright/skills/tokenwright/scripts/tw.py |
| 16 | Dispatch with `set_defaults(func=...)` | 7/20 | askwright/skills/askwright/scripts/ask.py, evergreen/scripts/evergreen.py |
| 17 | `sys.stdout.reconfigure(encoding="utf-8")` | 6/20 | evergreen/scripts/evergreen.py, everlast/scripts/everlast.py |
| 18 | JSON results carry an `"ok"` key | 6/20 | askwright/skills/askwright/scripts/ask.py, chainwright/skills/chainwright/scripts/chain.py |
| 19 | `from __future__ import annotations` / return type hints | 3/20 | evergreen/scripts/evergreen.py, evergreen/scripts/evergreen_wrapup.py |
| 20 | `PYTHONUTF8` referenced | 1/20 | pythonwright/hooks/pyguard.py |

File naming: lowercase snake_case, entry tool named by a short plugin abbreviation (`tw.py`, `qw.py`, `fw.py`, `lw.py`, `hw.py`) or the plugin name (`everlast.py`, `evergreen.py`, `ask.py`); helpers split into `<plugin>_<topic>.py` siblings (evergreen_*.py, chain_*.py). Scripts live in `skills/<skill>/scripts/` when a skill runs them, in repo-root `scripts/` for repo tooling (budget, eval, bump), `hooks/` for hook scripts. 20/20.

Header style: docstring first line is `name.py - what it does` or a plain sentence; often "Standard library only" / "Stdlib only" stated (chain.py, tw.py, mine.py, pyguard.py, qw.py). Harvested code is marked with `# harvestwright: <id> <source url> tier X <date>` comment lines above the docstring (hw.py, evergreen.py, chain_lanes.py).

## Tests (7 repos checked)

| Convention | Count | Examples |
|---|---|---|
| Top-level `tests/` folder, files `test_<script>.py` | 9/9 repos with tests (evergreen and everlast use `TESTS.md` + evals instead of a tests folder) | tokenwright/tests/test_tw.py, chainwright/tests/test_chain.py |
| Tests put the scripts folder on `sys.path.insert` and import the script as a module | 7/7 | quirkwright/tests/test_qw.py, pythonwright/tests/test_pyguard.py |
| unittest `TestCase` classes | 5/7 | tokenwright/tests/test_tw.py, quirkwright/tests/test_qw.py |
| CLI also exercised end to end with `subprocess` | 3/7 | chainwright/tests/test_chain.py, harvestwright/tests/test_hook.py |
| Runner `python -m unittest discover -s tests` (stated in README/AGENTS/CI) | 3 repos (chainwright, tokenwright, quirkwright) | |
| Runner `python -m pytest -q`, plain test functions | 2 repos (focuswright, lifewright) | focuswright/tests/test_fw.py, lifewright/tests/test_lw.py |
| `tests/fixtures/` for sample data | 4 repos (askwright, harvestwright, focuswright, lifewright) | |

## Exceptions worth knowing

- No shebang: budget.py, eval_summary.py, ab_eval.py (repo tooling run as `python scripts/x.py`), hw.py and chain_lanes.py (harvest comment lines come first).
- No argparse: tiny tools (budget.py, eval_summary.py read `sys.argv`), evergreen_worth.py (a module dispatched by evergreen.py), replay.py.
- evergreen_wrapup.py, evergreen_worth.py, everlast.py do not use `sys.exit(main())`; everlast.py and qw.py, tidy.py avoid pathlib in favour of `os.path`.
- The `"ok"` key and stdout reconfigure are not universal; treat them as the newer pattern (evergreen, everlast, askwright, chainwright, pythonwright) rather than a house rule.
