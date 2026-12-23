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
