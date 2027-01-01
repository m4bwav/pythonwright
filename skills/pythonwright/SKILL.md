---
name: pythonwright
description: "Write and run Python on the owner's machines without the failures that recur in their transcripts: one-liners that break in the shell, made-up script flags, guessed paths and JSON keys, cp1252 consoles, modules that live in another interpreter, the Windows python3 stub. Use whenever a task means running or writing Python from an agent shell (even a quick count or one-off script), when a Python call fails with UnicodeEncodeError, 'No module named', 'unexpected EOF', exit 49 or an argparse error, on 'which python has torch', 'write a CLI script', 'follow the house style'. Not for general Python questions the model already knows."
---

# pythonwright

Every rule below traces to a failure class mined from 33,544 Python tool calls in the owner's transcripts ([evidence](../../ai-docs/notes/evidence-summary.md)). General Python knowledge is not repeated here.

## Habits before running Python

1. **More than one line of Python goes in a `.py` file written with Write**, then run it. No heredocs (backslashes are mangled) and no nested quotes in `python -c` (bash ends in `unexpected EOF`). About 1,000 failures.
2. **Run `--help` before calling a script you did not write in this session.** Flags and subcommands get made up otherwise.
3. **Absolute paths for the script and its inputs;** create output folders with `Path(p).mkdir(parents=True, exist_ok=True)`.
4. **Every script you write that reads, writes or prints text:** `open(..., encoding="utf-8")`, and `sys.stdout.reconfigure(encoding="utf-8")` at the top. Git Bash stdout is cp1252, so `print` of non-ASCII crashes and default `open` writes mojibake.
5. **Look before parsing:** print the keys of an unfamiliar JSON object before indexing into it; check the exit code and that output is non-empty before `json.loads`.
6. **A run that may hang or take too long: `python <this folder>/scripts/stuck.py 90 python x.py`** in place of `timeout 90 python x.py`, with a limit below the shell tool's own. At the limit it says which line of your code each thread stood on; `timeout` leaves you guessing.
7. **A long run in the background or into a file: `python -u x.py > out.txt`**, and one print per step. Without `-u` the file stays empty until the program ends, looks like a hang, and holds nothing when the run is cut off ([more](references/environment.md#output-in-a-file)).

## Environment

Which interpreter has which modules, the console encoding, `python` vs `py` vs `python3`, and path traps: [references/environment.md](references/environment.md). Read it when a module is missing, output has non-ASCII text, or a path crosses Git Bash and Python.

## Writing a tool script

Conventions shared by the owner's existing CLI scripts (argument style, JSON output, exit codes, tests): [references/house-rules.md](references/house-rules.md). Follow them when writing a new script for a plugin or repo of theirs. A time limit on another program: copy [scripts/run_limited.py](scripts/run_limited.py); `subprocess.run(timeout=)` ends only the shell and leaves the program running. A script that starts ffmpeg or ssh gets `stdin=subprocess.DEVNULL` in the call; [scripts/child_stdin.py](scripts/child_stdin.py) finds the calls without it.

## Libraries

API changes since mid-2025 in the libraries the owner imports most (Pillow, numpy, playwright, torch, OpenCV, matplotlib, Blender): [references/library-drift.md](references/library-drift.md). Read it before writing code against one of them.

## Hooks

The plugin's hooks refuse the `python3` Store stub and a Python with nothing to run, warn about Git Bash paths inside Python code, and after a failure name the fix for cp1252 errors and the interpreters that do have a missing module. Every Python traceback is appended to `~/.pythonwright/failures.jsonl` (local only; `PYTHONWRIGHT_HOME` moves it) for the refresh to rank with `scripts/learn.py`. Details: [tier 1 notes](../../ai-docs/notes/tier1-guards.md).

Neighbour: Windows shell and host behaviour in general (heredoc escapes, CRLF, pids, auto mode) is quirkwright; this skill covers it only where Python is the thing that breaks.

## Step 0: freshness (every use, one read)

Read `evergreen.json` next to this file. If `verify_at_use` is true, re-check the due `volatile_claims` before relying on them, one search each (a plain string is always due; an object is due once its `checked` date plus `recheck_days`, default the unit's interval, is today or earlier), then stamp them (`evergreen.py claims <unit> --stamp due`). If `contradiction` is set or today is on or after `next_due`, tell the user in one line, do the task with the current content, then run the refresh (`evergreen-refresh`, or the procedure in MAINTENANCE.md) in the same session. If `tests.failing` is non-empty, say so in one line and run `evergreen-tune` after the task. Never block the task on a refresh unless the task depends on the stale claim. If this skill has a `SETUP.md` and this environment (operating system and agent harness) is not in `setup.envs`, or a step fails for a missing piece or a refused permission (401, 403), run `evergreen.py setup <unit>` and follow `evergreen-setup`: say what is missing and what it is for, install what is safe after saying so, walk the user through what only they can do (sign-ins, access requests), re-check, record what worked and how it went.

## While working: capture learnings

If the user corrects you, the same error happens twice, a workaround is found, or an environment fact is discovered, write it to `LEARNINGS.md` now (format in MAINTENANCE.md; check existing entries first: add, update, retire, or nothing). If a learning proves a claim above wrong, fix it here, log it in `CHANGELOG.md`, and set `contradiction` in `evergreen.json`.

## Maintenance

This skill is evergreen (topic: Python on the owner's machines: interpreters, encoding, and API drift in the third-party libraries their repos import (Pillow, numpy, playwright, torch, opencv, Blender bpy); tier `moderate`, currently every 30d, next due 2027-01-02). Files: `evergreen.json` (state), [RESEARCH.md](RESEARCH.md) (findings and search plan), [CHANGELOG.md](CHANGELOG.md) (every change, with reasons), [LEARNINGS.md](LEARNINGS.md) (lessons), [TESTS.md](TESTS.md) and `evals/evals.json` (the cases that prove it and the runs). Protocol: MAINTENANCE.md. Refresh with `evergreen-refresh`; test with `evergreen-test`; fix a failure with `evergreen-tune`; audit with `evergreen-audit`.
