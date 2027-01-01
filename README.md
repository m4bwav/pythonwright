# pythonwright

Helps AI coding agents write and run Python on one owner's Windows machines without repeating the failures in their own transcripts. It was built from 33,544 Python tool calls, of which about 10% failed, and every rule in it points back to a counted failure class. General Python knowledge the model already has is left out on purpose.

Most of those failures were not bad code. They were shell and environment trouble: a `python -c` string that bash cut short, a cp1252 console that could not print `é`, a module installed in a different interpreter, the Windows `python3` stub that exits 49 and prints nothing, a `/tmp` path inside Python code. The [evidence summary](ai-docs/notes/evidence-summary.md) has the counts.

## What you get

- **The skill** ([SKILL.md](skills/pythonwright/SKILL.md)): the habits that prevent most failures (multi-line Python goes in a file, `--help` before calling an unfamiliar script, absolute paths, UTF-8 set in the script, look at JSON before indexing it, a time limit that tells where it hung, `python -u` when the output goes to a file), plus references read only when they apply:
  - [environment.md](skills/pythonwright/references/environment.md): which interpreter has which modules, console encoding, path traps.
  - [house-rules.md](skills/pythonwright/references/house-rules.md): conventions for new CLI scripts.
  - [library-drift.md](skills/pythonwright/references/library-drift.md): API changes since mid-2025 in Pillow, numpy, playwright, torch, OpenCV, matplotlib and Blender.
- **Hooks** ([hooks/](hooks/)): refuse the `python3` Store stub and a Python with neither a program nor input (on Windows its prompt fails and restarts without end), warn about Git Bash paths inside Python code, and after a failure name the fix for cp1252 errors or the interpreters that do have the missing module. A `.py` file the agent writes is checked for syntax errors at once. Python tracebacks go to a local log, `~/.pythonwright/failures.jsonl`, for the next refresh to rank. The wiki lists [every refusal and note](https://github.com/m4bwav/pythonwright/wiki/What-The-Hooks-Do).
- **A time limit that holds** ([run_limited.py](skills/pythonwright/scripts/run_limited.py)): one function to copy into your own scripts. `subprocess.run(timeout=)` ends the shell and leaves the program running; `run_limited` ends everything the command started, on Windows, macOS and Linux.
- **Where it hangs** ([stuck.py](skills/pythonwright/scripts/stuck.py)): `python stuck.py 60 python x.py` instead of `timeout 60 python x.py`. At the limit it names the line each thread stood on, in the Python children too, and whether the program hangs there or is only slow. No change to the program, nothing to install.
- **A check for inherited input** ([child_stdin.py](skills/pythonwright/scripts/child_stdin.py)): lists the calls in your scripts that start a program without saying what it reads. In a shell loop ffmpeg and ssh eat the list, and a stray `q` cuts an ffmpeg file short without an error.
- **Scripts** ([scripts/](scripts/)): `mine.py` (count failure classes in transcripts), `imports.py` (rank the libraries your repos import), `learn.py` (rank logged failures the skill does not cover yet).

[Programs that hang](https://github.com/m4bwav/pythonwright/wiki/Programs-That-Hang) shows the three skill scripts at work.

The environment facts describe the owner's machines. On another machine, rerun `scripts/mine.py` and rewrite `references/environment.md` from your own counts; the habits and hooks carry over as they are.

## Install

New to this? Start with [Getting started](https://github.com/m4bwav/pythonwright/wiki/Getting-Started).

The hooks and scripts need [Python 3.9 or later](https://github.com/m4bwav/pythonwright/wiki/Install-Python); on Windows the hooks start it with `py -3`. The skill alone needs nothing. Errors and fixes: [Troubleshooting](https://github.com/m4bwav/pythonwright/wiki/Troubleshooting).

Claude Code:

```
claude plugin marketplace add m4bwav/pythonwright
claude plugin install pythonwright@pythonwright
```

Google Antigravity: `agy plugin install https://github.com/m4bwav/pythonwright`. It converts the hooks too, but they are written for Claude Code and untested there.

Or copy `skills/pythonwright/` into your agent's skills folder. The skill is plain markdown, so Copilot, Codex, Cursor and Gemini CLI can read it too; the hooks need a host that runs plugin hooks.

## Tests

```
py -3.14 -m unittest discover -s tests
```

The eval suite (trigger cases, decoys, and value cases with a no-skill baseline) is in [evals.json](skills/pythonwright/evals/evals.json); runs are logged in [TESTS.md](skills/pythonwright/TESTS.md).

## Keeping current

The skill is an evergreen unit: its library notes are re-researched every 30 days, and the failure log feeds what the next refresh looks at. See [MAINTENANCE.md](skills/pythonwright/MAINTENANCE.md).

## License

MIT. See [LICENSE](LICENSE).
