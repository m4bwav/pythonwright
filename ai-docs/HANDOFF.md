# pythonwright handoff

Status: waiting on Mark: askwright ask/pythonwright-repo (create the GitHub repo) before tier 6

Updated 2026-12-04.

Done and merged to local main:
- Tier 0 evidence ([notes/evidence-summary.md](notes/evidence-summary.md)).
- Tier 1 hooks ([notes/tier1-guards.md](notes/tier1-guards.md)); Mac check waived by Mark until tier 5.
- Tier 2 skill `skills/pythonwright/`: SKILL.md, references/environment.md, references/house-rules.md. Gate: tokenwright-skills 258 always-loaded tokens, no savings flagged.
- Tier 3 evergreen layer (tier moderate, 30 d, next due 2027-01-02): `scripts/imports.py`, references/library-drift.md, RESEARCH.md R-20261203-1..5, research notes in [notes/research/](notes/research/). Gate passed by an independent grader (every bullet checked against its primary source; `cv2.ml` left out as unconfirmed).
- Tier 4: post hook logs tracebacks to `~/.pythonwright/failures.jsonl`; `scripts/learn.py` ranks uncovered classes for refresh ([notes/tier4-learnings-loop.md](notes/tier4-learnings-loop.md)).
- Scope ruling (Mark): env rules in both plugins, self-contained. quirkwright side merged: m4bwav/quirkwright#14 (0.4.4).
- Tests: `py -3.14 -m unittest discover -s tests`, 10 OK.

- Tier 5 (merged): eval suite run with `evals-results/run_ab.py` + `stats.py` (TESTS.md T-20261204-1, -2). Triggers 6/6, decoys 0/6, outcome cases correct in both arms; with the skill, fewer failed calls (0-1 vs 1-2.7 per run) and outcome-1 44% faster and 16% cheaper after C-20261204-1 (UTF-8 habit in SKILL.md). Brand scan clean; README, SECURITY.md, LICENSE in.

- Tier 5 gate passed (T-20261204-3, 7/7): action-1 rewritten after an independent judge ruled the old prompt a valid one-liner; now passes 3/3. Worth verdict KEEP. Runner now in the repo: `skills/pythonwright/evals/run_case.py CASE_ID` (the old gitignored runner was lost with its worktree; keep runners out of evals-results/).

Next: tier 6 (repo, CI, release, installed copy, catalog), all after Mark answers the repo question. Mac test run still needs SSH (Ai/mac-server/ask/mac-ssh).

Waiting on Mark: askwright `ask/pythonwright-repo` (create GitHub repo: public, private, or later), served at http://127.0.0.1:47631/s/27b74edbfa2f/. README and CI ship after it; tests can run before.

Small rulings (flagged): user-correction mining dropped; Git-path check warns; `python3` refusal skipped with `|| python` fallback; general scripts routed to `py -3.14` because bare `python` hits the voxmel-lab venv on PATH (Mark may want to fix PATH); failure log keeps 200 chars of each command, local only.

Repo: local git only; ask/ and chain/ untracked.
