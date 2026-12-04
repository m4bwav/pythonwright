# Tier 0 evidence summary (2026-12-03)

Source: `scripts/mine.py` over every Claude Code transcript on the Windows PC (5,179 files, 33,544 Python tool calls, 3,310 failed, about 10%). The run takes about 15 s. Sub-causes come from two classifier subagents that sampled up to 120 examples per class: [hooks-exits.json](evidence/hooks-exits.json) and [tracebacks.json](evidence/tracebacks.json). Counts are estimates.

Ranked by count. Tags: tool, environment, house-rule, model-knowledge, library-version, not-python.

| # | Sub-cause | ~Count | Tag | What would prevent it | Owner today |
|---|---|---|---|---|---|
| 1 | Doubled backslash in a heredoc, refused by the hook | 780 | house-rule | Write .py files with Write/Edit, never heredocs | quirkwright hook (already blocks it, so this costs retries) |
| 2 | Real test or check failures (AssertionError, ok:false exits) | 590 | not-python | none (working as intended) | — |
| 3 | `python -c "..."` quoting breaks in bash (unexpected EOF) | 220 | environment | Put code over 1 line in a file; no nested quotes in -c | partly quirkwright |
| 4 | argparse flags or subcommands the model made up | 175 | model-knowledge | Run `--help` before calling an unfamiliar script | none |
| 5 | cp1252 console UnicodeEncodeError | 127 | environment | `PYTHONUTF8=1` / `-X utf8` / reconfigure stdout | none confirmed |
| 6 | Script path guessed or wrong cwd, output dir missing | 125 | model-knowledge | Absolute paths; `mkdir(parents=True, exist_ok=True)` | none |
| 7 | Module lives in another interpreter (PIL 55, numpy 42, youtube_transcript_api 23, torch 21) | 90 | environment | Map of which interpreter or venv holds what | none |
| 8 | Git Bash paths (/tmp, /c/) inside Python code | 85 | environment | Drive paths inside code | system prompt + quirkwright |
| 9 | Guessed JSON keys or types in one-liners | 75 | model-knowledge | Print the keys first | none |
| 10 | Empty or non-JSON output fed to json.loads | 68 | model-knowledge | Check the exit code and output before parsing | none |
| 11 | Auto-mode denials (pip install, uv sync) | 48 | not-python | — | — |
| 12 | Guessed library APIs (pytoshop and others) | 25 | library-version | Tier 3 research | none |
| 13 | `python3` resolves to the Windows Store alias stub (exit 49) | 15 | environment | Use `python` or `py` on Windows | quirkwright? |

User corrections: the channel is empty. Only 6 short human messages in the corpus mention Python and none corrects it, so Mark does not steer Python work by hand.

## Gate verdict

**Passes, with a surprise.** Several repeated classes would be prevented by an environment fact or a rule: rows 3, 5, 7, 8 and 13, about 540 hits together. Rows 4, 6, 9 and 10, about 440 hits, are habit rules. Lint and type tools (tier 1) catch little of what fails: almost no SyntaxError, NameError or ImportError at edit time. Most failures are runtime, shell or environment problems, not code quality.

The surprise is that the biggest preventable mass is shell and environment, which overlaps quirkwright. The scope question goes to Mark: build pythonwright on the environment map and habit rules (tiers 2 and 4 first, a lighter tier 1), or fold the environment rows into quirkwright. The tier 1 hooks should centre on runtime guards (PYTHONUTF8, the `-c` length/quote check, interpreter routing) rather than on ruff and pyright alone.
