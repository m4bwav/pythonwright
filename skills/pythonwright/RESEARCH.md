# Research: pythonwright

Findings that back [SKILL.md](SKILL.md). Changes they caused are logged in [CHANGELOG.md](CHANGELOG.md); procedural lessons live in [LEARNINGS.md](LEARNINGS.md); test runs and their evidence in [TESTS.md](TESTS.md); schedule and state in `evergreen.json`. Protocol: MAINTENANCE.md.

Topic: Python on the owner's machines: interpreters, encoding, and API drift in the third-party libraries their repos import (Pillow, numpy, playwright, torch, opencv, Blender bpy). Tier `moderate`. Last refresh 2026-12-03; next due 2027-01-02.

## Current understanding

- Most Python failures on the owner's machines are shell and environment problems, not code quality (tier 0 mining, 33,544 calls; [evidence](../../ai-docs/notes/evidence-summary.md)). Settled for the Windows PC; the Mac is unmeasured.
- The interpreter map ([references/environment.md](references/environment.md)) is a machine fact that drifts with every install; re-check before relying on it.
- Library drift is real but small in the evidence (about 25 failures). The libraries worth tracking are chosen by `scripts/imports.py` (repos importing them), not by popularity.
- Astral publishes an official uv skill; this unit points at it for general uv use and keeps only owner-specific rules.
- Python 3.15 makes UTF-8 mode the default; the cp1252 rules can go once 3.15 is the minimum interpreter on both machines.

## Open questions

- Is `cv2.ml` still in the OpenCV 5 base package? (not on the migration wiki; left out of the reference)
- Mac interpreter map and stdout encoding (tier 5).

## Search plan

Four tracks; every refresh runs at least one query on each (scope each to the period since the last refresh; add the year). Protocol §4 explains the tracks and how tooling, practice and testing findings are judged.

Subject (the goal and the latest thinking on reaching it):

- Release notes since last check: Pillow, numpy, playwright, patchright, torch, torchaudio, opencv-python, matplotlib, Blender Python API (`<lib> release notes <month year>`, PyPI JSON `upload_time`)
- Rerun `scripts/imports.py` and `scripts/mine.py`, and `scripts/learn.py` over the hook failure log (uncovered classes seen twice or more become LEARNINGS entries or rules); research any library that entered the top 10 or any new failure class
- Official forums of each tool, platform or vendor this unit depends on (announcements, deprecations, breaking changes and known bugs often land there before the docs): discuss.python.org (Packaging and Core Development), github.com/numpy/numpy releases, devtalk.blender.org (Python API); a vendor Discourse, community site or the tool repository's GitHub Discussions. Search announcements first, then known issues, since the last check (`site:<forum host> <terms> <month>`, or Discourse `/latest.json`, a category `.rss`, `search.json?q=<terms> after:<date>`). Staff posts are primary sources; user posts are leads to confirm.

Tooling (skills, plugins, MCP servers, scripts, knowledge graphs built for this subject):

- `path:SKILL.md "python agent"` on GitHub code search, sorted by recently updated; `npx skills find "python agent"` and skills.sh for install counts
- `https://registry.modelcontextprotocol.io/v0/servers?search=python agent`; fallback `"python agent" mcp server site:glama.ai OR site:pulsemcp.com`
- `"python agent" skill OR plugin OR "mcp server" <year> site:github.com`
- Most used: skills.sh weekly and 24-hour installs for `python agent` (never all-time; exclude meta and installer skills); `anthropics/claude-plugins-official` and `claude-plugins-community` searched for `python agent` (record the tier)
- Practitioner test on every candidate: commit in the last 90 days, issues answered, no bundled `*.test.*` or `conftest.py` from an unknown author, author has other work in the area, ships `evals/` or paired results; `path:SKILL.md "python agent" evals OR benchmark`
- Provenance tiebreaker: which model and reasoning setting wrote each candidate (`evals.json` / frontmatter `model`, README or changelog credit, commit messages); prefer the latest frontier model at its highest reasoning setting, read over inferred
- Supersession sweep: `"python agent" skill deprecated OR superseded OR archived <year>`; archive flag on every tool already listed here

Most discussed and the converged thinking (comment volume over points; what the most-used and most-discussed sources agree on becomes a claim in Current understanding):

- `hn.algolia.com/api/v1/search_by_date?query=python agent` and `site:reddit.com/r/ClaudeAI OR r/ClaudeCode "python agent" <month>`
- OpenAlex `works?search=python agent agent&sort=cited_by_count:desc&filter=from_publication_date:<last check>`; the two most-cited through Semantic Scholar

Practice (how others use AI agents on this goal, and everything in between):

- `"how I use" OR "my workflow" "python agent" "claude code" OR codex OR cursor <year>`
- `site:arxiv.org "python agent" agent "case study" OR empirical OR telemetry <year>`
- `"python agent" site:simonwillison.net OR site:latent.space OR site:anthropic.com/engineering <year>`; hn.algolia.com `"python agent" agent` sorted by date

Testing (how work on this subject is verified, and how skills for it are tuned):

- `"python agent" verify OR validate OR "smoke test" OR checker agent <year>` (what evidence shows the job was done)
- `path:SKILL.md "python agent" test OR eval OR evals` on GitHub; `"python agent" evals OR "eval suite" OR regression "agent skill" <year>`
- `site:arxiv.org "python agent" agent evaluation OR benchmark <year>`; promptfoo, Inspect or DeepEval docs for assertion types that fit this subject

Best sources (primary first): <official docs / changelog / official forums of the tools used / standards body / key papers; for tooling: skills.sh, the MCP registry, the anthropics plugin catalogs; for testing: the subject's own test tools and the eval-framework docs>. Sources that proved noisy: <list, so they are skipped next time; SEO "top 10" listicles and scraped mega-directories are noise by default>.

## Findings log

Newest first. One entry per material finding. `Track` is subject, tooling, practice, or testing. Full per-library findings with sources and dates: [ai-docs/notes/research/](../../ai-docs/notes/research/).

### R-20270101-1 · 2027-01-01 · Output that never reached its file
- Summary: a program that prints each half second, stopped after 2.2 s: 0 bytes in the file, 40 bytes (5 lines) with `-u` or `flush=True`. In the owner's transcripts about 630 of 732 background runs of Python had no `-u`. 200,000 printed lines take 0.3 s buffered and 1.7 s with `-u`. Measured with Python 3.14 on Windows. And `nargs="+"` without `action="extend"`: the last `--pr` wins without a message (86 such options in 39 files of 30 of his repositories).
- Track: practice
- Sources: own measurements
- Magnitude: 0.1
- Applied: C-20270101-1

### R-20261231-1 · 2026-12-31 · Where did it stand when time ran out
- Summary: from Dmitry Vostokov, Python Debugging for AI, Machine Learning, and Cloud Computing, 2024 (ch. 3, 12): name the class of the failure first, and take the stacks of all threads of a hanging process before ending it. The book does it with a memory dump and a native debugger; `faulthandler` of the standard library gives the Python lines without either. Need: of 99,730 shell calls in the owner's transcripts 26 ran out of time, 16 of them with Python in the command, and none said where. A crash without a traceback: one real case, so no rule for it.
- Tried on a deadlock of two threads (both lines named), a pool with one worker in a socket, a pattern of our own hook that took 4 s on a long input (the line named), and held out, loguru before the fix in its pull request 720 with the test of that fix: the log call inside a `__del__` inside a sink, and the lock it waits for, on one page. Python 3.9 to 3.14 on Windows.
- Checked by a second session: `faulthandler.dump_traceback_later(repeat=True)` reads the stacks of running threads. Under 20 looks in 4 s a program of nothing but Python calls ended with a segmentation fault in 7 of 12 runs on 3.14, 12 of 12 on 3.12 (Windows) and 5 of 12 on 3.14 in Linux; with the looks taken by a thread that holds the interpreter lock, in none of 60 on 3.9 to 3.14. Also mended there: the looks went into a data file of a program that had closed all it inherited, children that had ended long ago were told as if they hung, and a line about an unclosed file under `-W error`. Held out: anyio before its pull request 1207, where the worker's `write` to a full pipe is named in the child process.
- Track: subject
- Sources: the book, https://doi.org/10.1007/978-1-4842-9745-2; https://docs.python.org/3/library/faulthandler.html; https://github.com/Delgan/loguru/pull/720
- Magnitude: moderate
- Applied: C-20261231-2

### R-20261223-1 · 2026-12-23 · What a time limit in subprocess.run ends, and which program paths start
- Summary: limit 2 s, program of 12 s, Python 3.14.6 on Windows 11. `subprocess.run` was back after 12.1 to 12.5 s with captured output through a shell, npm, a program's child or an orphan of it; without a pipe after 2.0 s with the program still running. Ended in time: a program started from a list, through `py` or from a venv. On Linux (3.14.4) the call is back in time and the program goes on in the same cases.
- Three ways to end the tree: `taskkill /T` right after the limit misses a program whose parent has ended (12.2 s) and does nothing when the script itself is killed. A job object that ends its processes when it is closed got all twelve cases, in 2.0 to 2.1 s. `killpg` on a session of its own does the same on Linux, except when the script is killed or a program opens one more session.
- The command starts suspended and runs once it is in the job, so no child can start outside it. 60 starts beside 48 busy processes: none got out. 200 commands from 24 threads and 100 in a row: right answers, no handle left open.
- Paths: through cmd.exe `venv/Scripts/python.exe` and `./venv/Scripts/python.exe` fail, backslashes and full paths work. From a list the first fails when `NoDefaultCurrentDirectoryInExePath` is set, as in Claude Code's shells.
- Not built: a hint in the edit hook for `shell=True` with `timeout=`. In 45 days of transcripts 3 of 4,954 written or edited Python files held such a call.
- Track: subject
- Sources: own runs; https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects; https://docs.python.org/3/library/subprocess.html#subprocess.run
- Magnitude: 0.3
- Applied: C-20261223-1

### R-20261203-5 · 2026-12-03 · Practice: explicit UTF-8 and UTF-8 mode
- Summary: Claude Code's issue on `open()` without `encoding=` on Windows was closed as not planned; the corruption is silent. Agents' captured output is cp1252 on Windows. Keep both rules (environment.md).
- Track: practice
- Sources: https://github.com/anthropics/claude-code/issues/62828, https://github.com/rweijnen/claude-hooks/issues/41
- Magnitude: minor
- Applied: C-20261203-1

### R-20261203-4 · 2026-12-03 · Tooling: Astral uv skill
- Summary: Astral's official uv skill covers uv run, uvx, uv add and PEP 723. Point at it; add only what it lacks (no activated venv, no pip in uv venvs, name the interpreter).
- Track: tooling
- Sources: https://github.com/astral-sh/claude-code-plugins/blob/main/plugins/astral/skills/uv/SKILL.md
- Magnitude: minor
- Applied: C-20261203-1

### R-20261203-3 · 2026-12-03 · torch family
- Summary: torch.load weights_only default; torchaudio 2.9 I/O removal; CUDA 13 default wheels; TorchScript deprecated. Latest torch 2.15.0.
- Track: subject
- Sources: [torch.md](../../ai-docs/notes/research/torch.md)
- Magnitude: major
- Applied: C-20261203-1

### R-20261203-2 · 2026-12-03 · Pillow, numpy, playwright, OpenCV, matplotlib, Blender
- Summary: removals that break code a mid-2025 model writes (ANTIALIAS, np.float_, page.accessibility, devtools=True, Blender 5 Action API, OpenCV 5 contrib split, matplotlib 3.11 removals).
- Track: subject
- Sources: [pillow-numpy.md](../../ai-docs/notes/research/pillow-numpy.md), [playwright.md](../../ai-docs/notes/research/playwright.md), [cv-sci-blender.md](../../ai-docs/notes/research/cv-sci-blender.md)
- Magnitude: major
- Applied: C-20261203-1

### R-20261203-1 · 2026-12-03 · Creation pass
- Summary: five researcher subagents in parallel (four library groups, one tooling+practice). HN, Reddit and the Codex and Copilot trackers were not searched this pass; next refresh covers them. Libraries chosen by repo import counts. cost: 5 agents · 53 tool calls · about 380k subagent tokens
- Track: subject
- Sources: see the research notes
- Magnitude: n/a (initial)
- Applied: C-20261203-1
