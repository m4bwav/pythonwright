# pythonwright handoff

Status: in progress (tier 3)

Updated 2026-12-03.

Done: tier 0 (evidence: [notes/evidence-summary.md](notes/evidence-summary.md)). Tier 1 hooks merged; Mac check waived by Mark until tier 5 (askwright pythonwright-scope, consumed). Tier 2 merged to main: `skills/pythonwright/SKILL.md`, `references/environment.md`, `references/house-rules.md` (sources: notes/interpreter-map.md, notes/house-conventions.md). Gate: tokenwright-skills 258 always-loaded tokens, no savings; 9 tests OK.

Scope ruling (Mark): env rules live in both pythonwright and quirkwright, each self-contained. quirkwright side shipped: PR m4bwav/quirkwright#14 merged (references/python-host.md, 0.4.4).

Tier 3 in progress on branch `tier3`, worktree `../pythonwright-tier3` (commit 60721c1): `scripts/imports.py` (top imports: PIL 41 repos, numpy 34, playwright 16, torch 9, cv2 7, bpy 6), evergreen scaffold in skills/pythonwright. Research fragments land in `ai-docs/notes/research/*.md` (pillow-numpy, playwright, torch, cv-sci-blender, tooling-practice). Next: fold them into RESEARCH.md as R- entries, add a `references/library-drift.md` with volatile_claims in evergreen.json, check the gate (every claim has a primary source and date), merge tier3, then tier 4.

Small rulings (flagged): user-correction mining dropped; Git-path check warns, not refuses; `python3` refusal skipped with `|| python` fallback; general scripts routed to `py -3.14` because bare `python` hits the voxmel-lab venv on PATH (worth Mark fixing PATH).

Repo: local git only; GitHub repo waits on Mark (not yet asked on a page).
