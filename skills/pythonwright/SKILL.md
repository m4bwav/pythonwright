---
name: pythonwright
description: "Write and run Python on the owner's machines without the failures that recur in their transcripts: one-liners that break in the shell, made-up script flags, guessed paths and JSON keys, cp1252 consoles, modules that live in another interpreter, the Windows python3 stub. Use before running or writing Python from an agent shell, when a Python call fails with UnicodeEncodeError, 'No module named', 'unexpected EOF', exit 49 or an argparse error, on 'which python has torch', 'write a CLI script', 'follow the house style'. Not for general Python questions the model already knows."
---

# pythonwright

Every rule below traces to a failure class mined from 33,544 Python tool calls in the owner's transcripts ([evidence](../../ai-docs/notes/evidence-summary.md)). General Python knowledge is not repeated here.

## Habits before running Python

1. **More than one line of Python goes in a `.py` file written with Write**, then run it. No heredocs (backslashes are mangled) and no nested quotes in `python -c` (bash ends in `unexpected EOF`). About 1,000 failures.
2. **Run `--help` before calling a script you did not write in this session.** Flags and subcommands get made up otherwise.
3. **Absolute paths for the script and its inputs;** create output folders with `Path(p).mkdir(parents=True, exist_ok=True)`.
4. **Look before parsing:** print the keys of an unfamiliar JSON object before indexing into it; check the exit code and that output is non-empty before `json.loads`.

## Environment

Which interpreter has which modules, the console encoding, `python` vs `py` vs `python3`, and path traps: [references/environment.md](references/environment.md). Read it when a module is missing, output has non-ASCII text, or a path crosses Git Bash and Python.

## Writing a tool script

Conventions shared by the owner's existing CLI scripts (argument style, JSON output, exit codes, tests): [references/house-rules.md](references/house-rules.md). Follow them when writing a new script for a plugin or repo of theirs.

## Hooks

The plugin's hooks refuse the `python3` Store stub, warn about Git Bash paths inside Python code, and after a failure name the fix for cp1252 errors and the interpreters that do have a missing module. Details: [tier 1 notes](../../ai-docs/notes/tier1-guards.md).

Neighbour: Windows shell and host behaviour in general (heredoc escapes, CRLF, pids, auto mode) is quirkwright; this skill covers it only where Python is the thing that breaks.
