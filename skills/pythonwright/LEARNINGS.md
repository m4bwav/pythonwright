# Learnings: pythonwright

Procedural lessons for [SKILL.md](SKILL.md). Research findings live in [RESEARCH.md](RESEARCH.md); every change is logged in [CHANGELOG.md](CHANGELOG.md); test runs in [TESTS.md](TESTS.md); state in `evergreen.json`. Format and write-time gate: MAINTENANCE.md (LEARNINGS-FORMAT). Retired entries go to LEARNINGS-ARCHIVE.md with a reason.

Write an entry the moment a real signal happens: a user correction, the same error twice, a discovered workaround, an environment fact, a stated preference, a failed test or a failure in use. Check existing entries first, by meaning (`evergreen.py search "<the lesson>" --kinds learnings` finds near-duplicates in every registered unit): add / update / retire / none. Trigger and Hypothesis are required. Promote after three confirmations; retire when harmful > helpful.

## Active

### L-002 · 2026-12-14 · `isolated-mode-ignores-pythonioencoding`: `python -I` drops PYTHONIOENCODING, so cp1252 errors come back
- Trigger: `PYTHONIOENCODING=utf-8 python -I script.py` still raised a `UnicodeEncodeError` ('charmap' codec, a zero-width space) on a Windows console.
- Hypothesis: `-I` (isolated mode, used for scripts that read downloaded files) ignores every PYTHON* environment variable.
- Rule: run it as `python -I -X utf8`, or put `sys.stdout.reconfigure(encoding='utf-8')` at the top of the script; the environment variable never arrives. `pyguard.py pre` warns since 0.4.2.
- Evidence: a scan of two downloaded agendas, 2026-12-14; again 2026-12-31 with an inline `-I -c` over downloaded JSON (this entry had not been read), where `-X utf8` fixed it
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-31
