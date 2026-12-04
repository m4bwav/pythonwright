# pythonwright handoff

Status: waiting on Mark: askwright set pythonwright-scope (scope; mac-gate)

Updated 2026-12-03.

Done: tier 0 (evidence: [notes/evidence-summary.md](notes/evidence-summary.md)). Tier 1 built and merged to local main: `hooks/pyguard.py`, `hooks/hooks.json`, `scripts/replay.py`, 9 tests, `.claude-plugin/plugin.json`. Results and the dropped `bash -n` idea: [notes/tier1-guards.md](notes/tier1-guards.md). An independent grader subagent reviewed it; all its findings are fixed and tested.

Tier 1 gate: Windows Git Bash and PowerShell pass, overhead about 100 ms per call, replay catches real tier 0 classes. Open: the Mac run (SSH to 192.168.86.100 refused; a key-only SSH setup already waits on Mark in Ai/mac-server/ask/mac-ssh, so `ssh` answered there unblocks this too). Tier 2 waits on that gate.

Askwright set: `ask/pythonwright-scope` in the main clone (untracked; served at http://127.0.0.1:47631/s/38a15bb4f691/). Questions: `scope` (own env traps in pythonwright, fold into quirkwright, or hooks only) and `mac-gate` (enable SSH, waive until tier 5, or Mark runs tests himself). Read with `ask.py read ask/pythonwright-scope`.

Next, once answered: act on `mac-gate` (test over SSH or record the waiver), then tier 2 shaped by `scope`. If `scope` = fold, re-plan: env guards become quirkwright PRs.

Small rulings (flagged): user-correction mining dropped (empty channel); Git-path check warns rather than refuses (52 hits on successful calls; C:/tmp and D:/tmp exist); `python3` refusal skipped when a `|| python` fallback is chained.

Repo: local git only (main at the tier 1 merge); GitHub repo waits on Mark. Hooks are plugin-scoped and not installed anywhere.

Untested since: tier 0 sub-cause counts are subagent estimates from samples of at most 120.
