# Python environment on the owner's machines

Windows PC, mapped 2026-12-03 ([full map](../../../ai-docs/notes/interpreter-map.md)). Machine facts drift: when one matters, re-check it (`where python`, `py -0p`) before relying on it. Tier 0 row numbers refer to the [evidence](../../../ai-docs/notes/evidence-summary.md).

## Which interpreter

- **Bare `python` is not the system Python.** A venv's `Scripts` folder (voxmel-lab, 3.11) is first on PATH, so `python` and `py` both land there. For general scripts use **`py -3.14`** (`C:/Program Files/Python314`): it has pytest, ruff, PIL, numpy, requests, yaml.
- **`python3` is the Microsoft Store stub** (exit 49, prints nothing). Never use it on Windows; the hook refuses it. (row 13)
- **torch** is only in three venvs: `D:/ComfyUI/.venv` (3.14), voxmel-lab `.venv` and VoiceAgent `.venv` (3.11). Run torch work with that venv's `Scripts/python.exe` by absolute path. (row 7)
- **Not installed anywhere:** youtube_transcript_api. Use `uv run --with youtube-transcript-api script.py` rather than `pip install` (auto mode refuses installs; row 11).
- **uv** is `D:/Tools/uv/uv.exe` (0.12); its Pythons 3.9 to 3.14 are under `D:/Tools/uv/python`, mostly bare. For a one-off dependency prefer `uv run --with PKG`.
- After `No module named X`, the hook names the interpreters that have X. Switch interpreter; do not install.

`python -I` also leaves out the user's own site folder, so a module installed there is "missing" (numpy with `python` 3.14 here). `python -P` finds it and still keeps the script's and the current folder off the path. (measured 2026-12-23)

When probing for a module, run the probe from a clean folder: a stray `torch/` folder in the temp directory makes `find_spec` report torch where it is absent.

## Console encoding

stdout is **cp1252 in Git Bash** and utf-8 in PowerShell; `PYTHONUTF8` is not set. Printing non-ASCII from Git Bash raises `UnicodeEncodeError`. Run with `PYTHONUTF8=1 py -3.14 x.py` or `-X utf8`, and in scripts you write call `sys.stdout.reconfigure(encoding="utf-8")`. Open files with `encoding="utf-8"` always. (row 5)

## Output in a file

Python writes to a console line by line, but into a file or a pipe in blocks of thousands of letters. A program that prints a step every half second, stopped after 2.2 s, had left 0 bytes; with `-u`, or `flush=True` in the print, it had left all 5 lines. A restart of the PC ate a whole part of a long run that way. Of 732 Python runs that agents started in the background here up to 2027-01-01, about 630 had neither `-u` nor `PYTHONUNBUFFERED`.

`python -u x.py`, or `PYTHONUNBUFFERED=1` in front of a command that starts Python for you (a test runner, `uv run`, a script that runs another script): `-u` holds for that one process only, the variable for its children too. `stuck.py` sets it. It costs time only when a program prints a lot: 200,000 lines took 1.7 s in place of 0.3 s. `PYTHONUNBUFFERED=1` in the `env` of Claude Code's `settings.json` makes it the default for every run; that is the owner's setting, so ask first.

## No program and nothing to read

`python -`, a bare `python` and `python -i x.py` never end in an agent's shell on Windows. The input there is the null device, also without `< /dev/null`, and Windows counts it as a terminal: `sys.stdin.isatty()` is True. So Python shows its prompt instead of reading an empty program. The prompt of 3.13 to 3.14.10 fails on it and starts again, about 4 MB of traceback a second, which fills a drive when the output goes to a file. 3.12 and older, 3.14.11 and 3.15.0 end at once, and so does `PYTHON_BASIC_REPL=1`. The hook refuses such a call. For the same reason a script must not take `isatty()` as proof that somebody is there to answer. (measured 2026-12-29 on 3.9.25, 3.12.14, 3.13.15, 3.14.6 to 3.14.11 and 3.15.0; a 3.13 after .15 was not tried. `py -3.14` here is 3.14.6: an update ends the fault)

## Paths

- **No Git Bash paths inside Python code.** `/tmp/x` and `/c/Users/...` are translated for command arguments, not inside the code. Use `C:/Users/...` forward-slash drive paths, or `tempfile.gettempdir()`. (`C:/tmp` and `D:/tmp` exist, so `/tmp` sometimes seems to work, but only while Python alone touches the file.) (row 8)
- Use forward slashes in Windows paths in code and raw strings for regex; build a literal backslash with `chr(92)` when the code passes through a shell.
- **Not in the path of a program you start.** `venv/Scripts/python.exe` with `shell=True` or `os.system` gives "'venv' is not recognized", because cmd.exe reads the `/` as an option; from a list it fails with WinError 2 in Claude Code's shells. `str(Path("venv/Scripts/python.exe"))` works in both, and so does the full path. A program in the current folder itself needs the full path, `Path("run.cmd").resolve()`: `Path` drops a leading `./`, and those shells do not look there. (measured 2026-12-23)
- `os.environ` holds its names in capitals on Windows. To start a program without a variable use `env.pop(name.upper(), None)`: a filter that compares with the name as written leaves the variable in, without an error. (2026-12-23)
- Scripts and inputs by absolute path; the shell's cwd resets between tool calls. (row 6)

## One-liners

`python -c` is for one short expression with no inner quotes. Anything else goes in a file written with Write. (rows 1 and 3)

## Mac (192.168.86.100)

Not mapped yet (no SSH). `python3` is the normal name there. The tier 5 tests cover it.
