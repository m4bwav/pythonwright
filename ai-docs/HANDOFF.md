# pythonwright handoff

Status: in progress (tier 5 next)

Updated 2026-12-03.

Done and merged to local main:
- Tier 0 evidence ([notes/evidence-summary.md](notes/evidence-summary.md)).
- Tier 1 hooks ([notes/tier1-guards.md](notes/tier1-guards.md)); Mac check waived by Mark until tier 5.
- Tier 2 skill `skills/pythonwright/`: SKILL.md, references/environment.md, references/house-rules.md. Gate: tokenwright-skills 258 always-loaded tokens, no savings flagged.
- Tier 3 evergreen layer (tier moderate, 30 d, next due 2027-01-02): `scripts/imports.py`, references/library-drift.md, RESEARCH.md R-20261203-1..5, research notes in [notes/research/](notes/research/). Gate passed by an independent grader (every bullet checked against its primary source; `cv2.ml` left out as unconfirmed).
- Tier 4: post hook logs tracebacks to `~/.pythonwright/failures.jsonl`; `scripts/learn.py` ranks uncovered classes for refresh ([notes/tier4-learnings-loop.md](notes/tier4-learnings-loop.md)).
- Scope ruling (Mark): env rules in both plugins, self-contained. quirkwright side merged: m4bwav/quirkwright#14 (0.4.4).
- Tests: `py -3.14 -m unittest discover -s tests`, 10 OK.

Next: tier 5 (plan). evals/evals.json still has TODO prompts: fill per evergreen-test (2 triggers, 2 decoys, action case proven by hook output or files, outcome case), baseline run, then evergreen-worth A/B; brand-neutral scan; README, SECURITY.md. Mac run of the tests still needs SSH (Ai/mac-server/ask/mac-ssh).

Waiting on Mark: askwright `ask/pythonwright-repo` (create GitHub repo: public, private, or later), served at http://127.0.0.1:47631/s/27b74edbfa2f/. README and CI ship after it; tests can run before.

Small rulings (flagged): user-correction mining dropped; Git-path check warns; `python3` refusal skipped with `|| python` fallback; general scripts routed to `py -3.14` because bare `python` hits the voxmel-lab venv on PATH (Mark may want to fix PATH); failure log keeps 200 chars of each command, local only.

Repo: local git only; ask/ and chain/ untracked.
