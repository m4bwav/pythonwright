# House rules for tool scripts

From 20 of the owner's existing plugin scripts ([survey](../../../ai-docs/notes/house-conventions.md), 2026-12-03). Counts are out of 20. Follow the strong ones; the weak ones are the newer style, so prefer them in new code.

## Strong (15+ of 20)

- Standard library only; other imports are sibling scripts in the same folder (20).
- Module docstring with a one-line summary at the top (20).
- Open files with `encoding="utf-8"` (19).
- `if __name__ == "__main__":` guard (18).
- Output is JSON from `json.dumps` (18).
- argparse (15), with `add_subparsers` for subcommands (13).
- `#!/usr/bin/env python3` shebang (15). It is for macOS and Linux; on Windows run the script with `python` or `py -3`.

## Newer style (prefer in new scripts)

- `main()` returns an int, called as `sys.exit(main())` (13).
- One JSON object per run with an `"ok"` key (6).
- `sys.stdout.reconfigure(encoding="utf-8")` at start (6), so cp1252 consoles cannot crash the output.
- State the minimum version in the docstring, "Python 3.9+" (7).
- pathlib over `os.path` (12 vs 13: mixed, so match the file you edit).

## An option that takes several values

- `add_argument("--pr", nargs="+", action="extend")`. With `nargs` alone, `--pr A --pr B` keeps only B and says nothing: a command here lost five of six links that way. With `extend` both `--pr A B` and `--pr A --pr B` work.
- A `default=["x"]` stays in front of what the user gives with `extend` and `append`. Leave the default at None and fill it in after parsing.

## A time limit on another program

- `subprocess.run(..., timeout=N)` ends only the process it started. With `shell=True`, npm, a `.cmd` or a program that starts others, the work goes on after the limit. On Windows a call that captures output does not even come back before the work is done: a limit of 2 s on a program of 12 s came back after 12.1 s. A test run left like that held 150 GB of memory for two hours.
- Use `run_limited(cmd, timeout, ...)` from [run_limited.py](../scripts/run_limited.py). It is one file to copy beside your script. Arguments, result and errors are those of `subprocess.run`; at the limit everything the command started is ended and the call is back (2.0 to 2.1 s in the same test, for eleven ways to start the program).
- `subprocess.run` is enough for a program started from a list that starts no others.

## A program that hangs
<!-- harvestwright: python-debugging-for-ai-machine-learning https://doi.org/10.1007/978-1-4842-9745-2 tier - 2026-12-31 -->

- A hang is evidence as long as it lives: look at the stacks first, end it second. [stuck.py](../scripts/stuck.py) does both: `python stuck.py 60 python x.py`. The same line in every look is a hang (a lock, a socket, a read from the keyboard) or one long call; several lines in turn mean that it is slow, and where. It sees the Python children too, a pool's workers for instance.
- It needs Python programs started without `-I`, `-E` or `-S`. Text in a full memory dump or a stack can hold secrets; stuck.py prints file, line and function only, and the first 300 characters of the command line.
- A server or a scheduled job of yours that hung once: `faulthandler.dump_traceback_later(seconds, exit=True)` at its start and `cancel_dump_traceback_later()` when the work is done. In pytest: `-o faulthandler_timeout=60 -o faulthandler_exit_on_timeout=true` (the second since pytest 9). Leave out `repeat=True`: it reads the stacks while they change, and looks every 0.2 s ended a busy program with a segmentation fault in about every second run.
- `python -m pdb -p PID` (3.14) attaches to a running program, but answers only while Python code runs: in a wait for a lock or a socket it said nothing for 10 seconds.
- Two locks: take them in the same order everywhere, and with `with`. An `acquire` whose `release` stands further down stays held when an exception is caught between them.

## What another program reads

- A program started with `subprocess.run([...])` inherits the standard input of your script. ffmpeg reads key presses from it: in `while read f; do python tool.py "$f"; done` it eats the rest of the list, and a `q` in there ends the file early, with exit code 0 and no message. ssh eats the list too.
- Say it in every call: `stdin=subprocess.DEVNULL`, or `input=...` when the program has to read something. Leave it out only for a program the user types into.
- [child_stdin.py](../scripts/child_stdin.py) lists the calls that say nothing (`--only ffmpeg,ssh` for the files that mention these) and exits with 1 when there are any, so a test can hold the rule.
- Seen on 2026-12-23 in eleven of the owner's repositories that call ffmpeg.

## State files a script reads, changes and writes back
<!-- harvestwright: mini-agent https://github.com/MiniMax-AI/Mini-Agent tier - 2026-12-22 -->
<!-- harvestwright: the-pragmatic-programmers-elisabeth-hendrickson-explore https://pragprog.com/titles/ehxta/explore-it/ tier - 2026-12-29 -->

- Only a missing file (`FileNotFoundError`) means "start empty". If the file is there but cannot be read, stop with its path and a non-zero exit, and leave it alone. `except (OSError, ValueError): return {}` in the loader makes the next save replace everything in the file with the one new entry, and the command still exits 0.
- That handler is fine where nothing is written back, or where the file is a cache the script can rebuild.
- Seen on 2026-12-22 in 11 places in six of the owner's public repos, each read by hand. The worst: a stray comma in Claude Code's `settings.json`, and tokenwright's `tidy.py unpark` left `{}`.
- Read with `encoding="utf-8-sig"`: Excel ("CSV UTF-8") and Windows PowerShell put a byte order mark in front, and with plain `utf-8` JSON fails and the first CSV column is called `\ufeffid`.
- Build the whole text first, write it to a file beside the old one, with the process id in its name (two runs at once must not share it), then `os.replace`. While Excel holds the old file open that raises a `PermissionError` naming the temporary file: delete it and name the real one. `csv.DictWriter` on the open file raises at a column it does not know, and by then `open(path, "w")` has emptied the file.
- Before you append a line, look at the last byte: without a line end there, two records become one. In a CSV file, take the column order from the file's own first line. Change the rows you read; rows built anew from the columns you know drop those the user added.
- Check it: testwright's `tw.py badfile FILE --cmd "..."` runs the command on 11 to 13 damaged copies and names those it crashes on, spoils or empties. On 2026-12-29 it found such losses in three of the owner's public plugins, each with exit code 0.

## Tests

- Top-level `tests/` folder, `test_<script>.py`, the script imported after `sys.path.insert`.
- unittest, run with `python -m unittest discover -s tests` (5 of 7). Repos that already use pytest (focuswright, lifewright) keep `python -m pytest -q`.
- Skill-only repos with no code tests use TESTS.md and evals instead.
