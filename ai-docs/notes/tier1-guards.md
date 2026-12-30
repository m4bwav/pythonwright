# Tier 1: runtime guards (2026-12-03)

Plugin-scoped hooks in [hooks/hooks.json](../../hooks/hooks.json), logic in [hooks/pyguard.py](../../hooks/pyguard.py) (stdlib only, always exits 0, quiet when nothing is wrong). Tier 0 showed that lint and type tools catch almost nothing that fails, so tier 1 targets the runtime classes in [evidence-summary.md](evidence-summary.md).

| Hook | Event | What it does | Tier 0 row |
|---|---|---|---|
| `pre` | PreToolUse Bash, PowerShell | Refuses `python3` when it resolves to the Windows Store stub, unless a `python` fallback is chained with `\|\|`. Since 0.4.0 also a Python with no program and nothing to read | 13 |
| `pre` | same | Warns (does not refuse) about Git Bash paths (`/tmp/`, `/c/...`) inside `python -c` code or a heredoc fed to python | 8 |
| `post` | PostToolUse Bash, PowerShell | After cp1252 `UnicodeEncodeError`: says to set `PYTHONUTF8=1` or use `-X utf8` | 5 |
| `post` | same | After `No module named X`: probes `.venv`, `py -0p` interpreters and `python` for X and names the ones that have it | 7 |
| `edit` | PostToolUse Write, Edit on `*.py` | Syntax check: ruff (`E9,F63,F7,F82`) if on PATH, else `compile()` | (little evidence; kept because it costs about nothing) |

## Replay (the gate's "caught a real class")

`scripts/replay.py` runs the guards over every mined failure (`mine.py --examples 100000 --cmd-chars 0`) and over every successful call (`--successes`). Each takes about 15 s.

- Failures: 301 of 3,310 flagged: 79 Git-path warnings, 66 cp1252 hints, 20 python3 refusals, 136 missing-module hints (PIL 34, numpy 25, playwright 14, youtube_transcript_api 11, torch 8, ...).
- Successful calls: 74,323 checked. 10 would be refused (all python3 probes of the stub that printed nothing, so the refusal still helps) and 52 warned. The Git-path check is a warning because of these 52: `C:/tmp` and `D:/tmp` exist on this PC, so `/tmp` inside Python works when only Python touches the file.

## Dead end: a `bash -n` guard for `unexpected EOF`

305 failures end in `bash: -c: line N: unexpected EOF while looking for matching '`. A pre hook running `bash -n` on the command found only 2: the recorded commands parse cleanly offline, so the error comes from how the harness runs them (quirkwright's note that the Bash tool collapses doubled backslashes is one such change). Dropped; the prevention is the habit rule "write Python to a .py file with Write" (tier 2).

## Overhead and platforms

- About 100 ms per hook call on the Windows PC (5 runs of `py -3 pyguard.py pre`: 0.48 s). Missing-module probing runs only after a failure (up to 5 s per interpreter).
- The command line `py -3 ... 2>/dev/null || python3 ...` was run in Git Bash and in PowerShell 7 with the same result.
- Mac: not run. SSH to 192.168.86.100 is refused (port 22 closed). The Windows-only checks are behind `os.name == "nt"`, and the unit tests cover `win=False`. The gate stays open on this item.

## Independent review

A separate grader subagent found: quoted text read as commands (`git commit -m "fix; python3 ..."` was refused), the `py -3 x || python3 x` fallback refused, a real Store-installed Python mistaken for the stub, `'/tmp'` and `'/c/foo'` missed, no timeout on ruff, and serial module probes that could pass the 15 s hook timeout. All fixed: quotes are masked before command matching, the stub check looks for a `PythonSoftwareFoundation.Python.3*` package folder, probes run in parallel inside an 8 s budget. Each case is now a test.

Tests: `python -m unittest discover -s tests` (9 tests).

## Mac check waived (2026-12-03)

Mark chose to waive the Mac run until tier 5 tests (askwright set pythonwright-scope, question mac-gate). The tier 1 gate is passed on Windows; tier 5 must run the suite on the Mac.
