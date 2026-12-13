# Learnings: pythonwright

Procedural lessons for [SKILL.md](SKILL.md). Research findings live in [RESEARCH.md](RESEARCH.md); every change is logged in [CHANGELOG.md](CHANGELOG.md); test runs in [TESTS.md](TESTS.md); state in `evergreen.json`. Format and write-time gate: MAINTENANCE.md (LEARNINGS-FORMAT). Retired entries go to LEARNINGS-ARCHIVE.md with a reason.

Write an entry the moment a real signal happens: a user correction, the same error twice, a discovered workaround, an environment fact, a stated preference, a failed test or a failure in use. Check existing entries first, by meaning (`evergreen.py search "<the lesson>" --kinds learnings` finds near-duplicates in every registered unit): add / update / retire / none. Trigger and Hypothesis are required. Promote after three confirmations; retire when harmful > helpful.

## Active

<!-- Example (delete once you have a real entry):
### L-001 · 2026-12-03 · One-line lesson in plain words
- Trigger: what happened, with dates or counts
- Hypothesis: why
- Rule: the shortest instruction that prevents the trigger
- Evidence: C-20261203-1, T-20261203-1, confirmed 2026-12-03
- Scope: skill | repo:<slug> | env:<name> | global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-03
-->

### L-002 · 2026-12-14 · `isolated-mode-ignores-pythonioencoding`: `python -I` drops PYTHONIOENCODING, so cp1252 errors come back
- Observation: `PYTHONIOENCODING=utf-8 python -I script.py` still raised `UnicodeEncodeError: 'charmap' codec can't encode character '\u200b'` on a Windows console. `-I` (isolated mode, used for scripts that read downloaded files) ignores every PYTHON* environment variable.
- Rule: in any script run with `-I`, put `sys.stdout.reconfigure(encoding='utf-8')` at the top instead of relying on the environment variable.
- Evidence: parcelwright hand-pulls session, Clayton and Stockbridge agenda scans, 2026-12-14.
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-14
