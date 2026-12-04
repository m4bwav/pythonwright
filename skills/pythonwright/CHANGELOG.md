# Changelog: pythonwright

Every change to [SKILL.md](SKILL.md) and its companions, newest first, each with the reason. Reasons cite findings in [RESEARCH.md](RESEARCH.md) (`R-`), lessons in [LEARNINGS.md](LEARNINGS.md) (`L-`), and test runs in [TESTS.md](TESTS.md) (`T-`). State in `evergreen.json`. Protocol: MAINTENANCE.md.

Entry shape: `### C-YYYYMMDD-n · date · one-line summary`, then `because:` (IDs or "user request"), `files:` (file and section), and a sentence on what changed. Cite section headings, not line numbers.

### C-20261204-1 · 2026-12-04 · UTF-8 habit moved into SKILL.md
- because: T-20261204-1
- files: SKILL.md (Habits before running Python, item 4)
- The cp1252 rule lived only in references/environment.md, read after a failure; with the skill loaded, scripts still crashed on print 3/3. Now a habit: utf-8 on open and stdout.reconfigure in every script.

### C-20261203-1 · 2026-12-03 · Created as an evergreen unit
- because: user request
- files: SKILL.md, RESEARCH.md, LEARNINGS.md, evergreen.json (skills: also TESTS.md and evals/evals.json)
- Initial version. Tier `moderate`, interval 30d. See R-20261203-1 for the research basis; the first test run, for a skill, is logged in TESTS.md.
