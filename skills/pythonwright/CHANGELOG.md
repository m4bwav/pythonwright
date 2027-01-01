# Changelog: pythonwright

Every change to [SKILL.md](SKILL.md) and its companions, newest first, each with the reason. Reasons cite findings in [RESEARCH.md](RESEARCH.md) (`R-`), lessons in [LEARNINGS.md](LEARNINGS.md) (`L-`), and test runs in [TESTS.md](TESTS.md) (`T-`). State in `evergreen.json`. Protocol: MAINTENANCE.md.

Entry shape: `### C-YYYYMMDD-n · date · one-line summary`, then `because:` (IDs or "user request"), `files:` (file and section), and a sentence on what changed. Cite section headings, not line numbers.

### C-20270101-1 · 2027-01-01 · Long runs with their output in a file, options with several values (0.5.1)
- because: R-20270101-1; runs looked hung or left nothing behind, and repeated options lost values without a word
- files: SKILL.md (Habits, 7), references/environment.md (Output in a file), references/house-rules.md (An option that takes several values), version files
- `python -u` for a run in the background or into a file, `action="extend"` beside `nargs`.

### C-20261231-2 · 2026-12-31 · stuck.py: where a program hangs (0.5.0)
- because: R-20261231-1; the plugin said how to end a program that runs too long and nothing about finding out where it stood
- files: scripts/stuck.py (new), SKILL.md (Habits, 6), references/house-rules.md (A program that hangs), tests/test_stuck.py, README.md
- `stuck.py SECONDS COMMAND...` puts 20 looks at all thread stacks into every Python of the command, through a `sitecustomize` of its own, and tells at the limit what they saw. Output is not buffered, so what the program printed is not lost. In time it is silent and passes the exit code on.
- The looks come from a thread of the interpreter, with `faulthandler`'s timer behind it for a native call that lets nothing else run. The timer alone ended busy programs with a segmentation fault (R-20261231-1).

### C-20261231-1 · 2026-12-31 · Warn when an encoding variable is set for `python -I` (0.4.2)
- because: L-002 happened a second time; isolated mode ignores PYTHONUTF8 and PYTHONIOENCODING, and the hint after the failure named the variable first
- files: hooks/pyguard.py (isolated_without_utf8, post_hint), tests/test_pyguard.py, LEARNINGS.md (L-002)
- The warning names `python -I -X utf8`; the hint after a failure says which of its fixes works with `-I`.

### C-20261229-2 · 2026-12-29 · State files: byte order mark, append, write in one step (0.4.1)
- because: a run on damaged copies of their files found data loss in steerwright, finwright and trustwright, which the rule of 0.1.1 did not cover: a list emptied by a column the user had added, two records joined into one, all entries gone after a byte order mark
- files: references/house-rules.md (State files a script reads, changes and writes back)
- Four lines more, the last one names the check, testwright's `tw.py badfile`.

### C-20261229-1 · 2026-12-29 · Refuse a Python that has nothing to run (0.4.0)
- because: `python - < /dev/null` never ends on Windows. It had held three sessions for 2 to 10 minutes each and wrote 27 MB of traceback in 8 seconds. Python repaired it in 3.14.11 and 3.15.0; older versions stay in use, and even there such a call does nothing.
- files: hooks/pyguard.py (no_program), references/environment.md (No program and nothing to read), SKILL.md (Hooks), tests/test_pyguard.py
- The hook refuses `python -`, a bare `python` and `python -i x.py` when no heredoc, pipe or file feeds them. In 91,043 shell calls of 2026-12 it stops seven: those three, three that were trying the fault out, and one bare `python` typed by mistake. It leaves a `python` alone that is an entry of an array, a label of `case` or a line of a PowerShell here-string.

### C-20261223-2 · 2026-12-23 · A check for programs that read the caller's standard input (0.3.0)
- because: eleven repositories that call ffmpeg had the fault: in a shell loop the list was lost, and a `q` on the input cut a file short with exit code 0.
- files: scripts/child_stdin.py (new), references/house-rules.md (What another program reads), SKILL.md (Writing a tool script), hooks/pyguard.py (three calls), tests/test_child_stdin.py (new), README.md
- `child_stdin.py` lists every call that starts a program without `stdin=` or `input=`, through `subprocess`, `asyncio` and `run_limited`, also under another name. A test shows the loss (one round of three) and the cure (three of three), another keeps this repository's own scripts clean.

### C-20261223-1 · 2026-12-23 · A time limit that ends the whole tree, and program paths for cmd.exe (0.2.0)
- because: R-20261223-1
- files: scripts/run_limited.py (new), references/house-rules.md (A time limit on another program), references/environment.md (Which interpreter: `-I` and `-P`; Paths: programs, names in `os.environ`), SKILL.md (Writing a tool script), hooks/pyguard.py (post_hint), tests/test_run_limited.py (new), tests/test_pyguard.py
- `run_limited` takes the arguments of `subprocess.run`, but at the limit it ends everything the command started: with a job object on Windows, with the process group elsewhere. The rule "forward slashes in Windows paths" now names its exception. The cp1252 hint fires on the error's own line only: before, reading a file that mentions the error set it off (38 times in 45 days; all 78 real failures keep it).

### C-20261222-1 · 2026-12-22 · House rule: a state file that cannot be read is not an empty one (0.1.1)
- because: the fault was found in MiniMax-AI/Mini-Agent (https://github.com/MiniMax-AI/Mini-Agent), then in 11 places in six other public repositories.
- files: references/house-rules.md (State files a script reads, changes and writes back)

### C-20261204-2 · 2026-12-04 · Description covers quick one-off Python tasks
- because: T-20261204-1, T-20261204-2
- files: SKILL.md (frontmatter description)
- The skill was not invoked on "Using Python, count rows..." (0/6). The new wording ("even a quick count or one-off script") raised that to 3/6, and the decoys still did not fire.

### C-20261204-1 · 2026-12-04 · UTF-8 habit moved into SKILL.md
- because: T-20261204-1
- files: SKILL.md (Habits before running Python, item 4)
- The cp1252 rule lived only in references/environment.md, read after a failure; with the skill loaded, scripts still crashed on print 3/3. Now a habit: utf-8 on open and stdout.reconfigure in every script.

### C-20261203-1 · 2026-12-03 · Created as an evergreen unit
- because: user request
- files: SKILL.md, RESEARCH.md, LEARNINGS.md, evergreen.json (skills: also TESTS.md and evals/evals.json)
- Initial version. Tier `moderate`, interval 30d. See R-20261203-1 for the research basis; the first test run, for a skill, is logged in TESTS.md.
