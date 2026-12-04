# Tier 4: learnings loop (2026-12-03)

- The post hook (`hooks/pyguard.py`, `log_failure`) appends every Python traceback seen in a Bash or PowerShell result to `~/.pythonwright/failures.jsonl` (or `$PYTHONWRIGHT_HOME`): time, exception class, message (200 chars), command (200 chars), whether a hint was given. Local only, never sent anywhere. Failures in the hook's own logging are swallowed.
- `scripts/learn.py` groups the log by class and message shape and lists uncovered groups seen at least twice: the refresh turns each into a LEARNINGS.md entry (evergreen-learn) or a rule. The RESEARCH.md search plan runs it with `mine.py` and `imports.py` at every refresh.
- In-session lessons use the skill's "While working: capture learnings" section (from evergreen init).
- Checked: unit test (traceback logged, plain exit not logged); end to end, two hook runs with a KeyError gave one uncovered candidate of count 2.
- Not done: no evidence yet that the log fills in real use; tier 5 checks it.
