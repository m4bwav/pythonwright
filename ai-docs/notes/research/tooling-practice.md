# pythonwright research: tooling and practice (as of 2026-12-03)

Primary sources only; pages fetched unless marked "search result only". "n.d." means no date was visible on the page.

## Track 1: tooling (existing skills, plugins, MCP servers, hooks)

| # | Finding | What it changes for pythonwright | Source | Date |
|---|---|---|---|---|
| T1 | Astral ships an official agent plugin with a `uv` skill: always use uv, `uv run` for scripts, `uvx` for one-off tools, `uv add` and never bare `pip` in uv projects, `uv check --script` for PEP 723 scripts; no Windows or encoding content. | Point at it for generic uv usage; do not duplicate. pythonwright adds only what it lacks: Windows quoting, cp1252, interpreter choice, flag and JSON-key checking. | https://github.com/astral-sh/claude-code-plugins/blob/main/plugins/astral/skills/uv/SKILL.md | last commit 2026-11-09 (verified 2026-12-03) |
| T3 | rweijnen/claude-hooks proposes documenting `PYTHONUTF8=1` in the agent's settings env block rather than auto-installing it, because it changes every Python child process; notes Python 3.15 makes UTF-8 mode default. | Ship the env setting as a documented, opt-in setup step plus a hook check, not a silent global change; keep the rule until 3.15 is the floor. | https://github.com/rweijnen/claude-hooks/issues/41 | 2026-11-05 (verified 2026-12-03) |

Top picks: T1 (point at, do not copy), T3 (adopt the env-var recommendation with its caveat). No existing skill covers pythonwright's core (Windows shell quoting, interpreter resolution, flag/JSON-key verification), so build it.

## Track 2: practice (lessons from people using agents with Python)

| # | Finding | What it changes for pythonwright | Source | Date |
|---|---|---|---|---|
| P1 | Claude Code writes `open()` without `encoding=`; on Windows this silently corrupts UTF-8 (mojibake passes JSON validation and linters). Closed as not planned, then a follow-up issue was filed. | The host will not fix it: the skill must require `encoding="utf-8"` on every text open and can check for it (PEP 597 `EncodingWarning` via `-X warn_default_encoding`). | https://github.com/anthropics/claude-code/issues/62828 ; https://github.com/anthropics/claude-code/issues/72329 | 62828 opened 2026-05-27, closed 2026-06-27; 72329 opened 2026-06-29, closed 2026-08-16 (verified 2026-12-03) |
| P2 | Piped stdout on Windows uses the ANSI code page, so agent-run scripts crash on arrows, emoji, Greek; fix with `PYTHONUTF8=1` or `PYTHONIOENCODING=utf-8`. | Make UTF-8 mode the default way to invoke Python on Windows (`python -X utf8` or env), and teach the traceback signature so agents fix it in one step. | https://github.com/rweijnen/claude-hooks/issues/41 | 2026-11-05 (verified 2026-12-03) |
| P3 | Projects that moved to uv still had CLAUDE.md and hooks assuming an activated venv; fix was explicit `uv run` commands and allowlisting `Bash(uv run *)`. | Never rely on venv activation; always call `uv run` or the venv's interpreter by absolute path. Suggest the allowlist entry. | https://github.com/opensanctions/opensanctions/issues/5844 | 2026-10-06 |
| P4 | `uv venv` creates venvs without pip, so agent scripts calling `python -m pip` fail; fixes fall back to `uv pip install --python <interpreter>`. | Install rule: in uv venvs use `uv add` / `uv pip install --python`; never assume pip exists. | https://github.com/protoLabsAI/protoAgent/pull/4385 ; https://github.com/anymorph-ai/Claudable/pull/19 | 4385 merged 2026-10-19; 19 opened 2025-09-02 (verified 2026-12-03) |
| P5 | `uv pip install` without a target venv installed into the wrong environment, giving "No module named X" at runtime. | Always name the target interpreter; check with `python -c "import sys; print(sys.executable)"` before installing. | https://github.com/anymorph-ai/Claudable/pull/19 | opened 2025-09-02, unmerged (verified 2026-12-03) |
| P6 | PEP 723 inline metadata plus `uv run script.py` is the recommended portable pattern for skill scripts: deps and `requires-python` travel with the file, no setup. | Default template for any new standalone script: PEP 723 header + `uv run`; stdlib-only scripts can skip it. | https://elite-ai-assisted-coding.dev/p/uv-for-portable-python-in-agent-skills | 2025-12-14 |

Gaps: HN and Reddit threads were not fetched this pass (fetchwright could read Reddit); Codex and Copilot trackers not searched specifically.

## Unverified leads (not used by the skill)

Undated or search-result-only; not fetched in the 2026-12-03 verification pass.

| # | Finding | What it changes for pythonwright | Source | Date |
|---|---|---|---|---|
| T2 | Dozens of community uv / uv-script skills exist (s2005/uv-skill, laurigates uv-run, wcygan uv-scripts, scott-arne uv-stack-skill), all variations on PEP 723 plus `uv run`. | Nothing to build on beyond Astral's; treat as evidence the pattern is standard. Do not install several, they would overlap. | https://github.com/s2005/uv-skill ; https://skills.lc/laurigates/claude-plugins/laurigates-claude-plugins-python-plugin-skills-uv-run-skill-md (search result only) | n.d. |
| T4 | Python-execution MCP servers exist (Pydantic mcp-run-python: Pyodide/Deno WASM sandbox; sandbox-mcp; Docker sandboxes). They run code in isolation, not on the host interpreter. | Not a fit: Mark's failures are about the real host Python on Windows and Mac. Mention only as an option for untrusted snippets. | https://pypi.org/project/mcp-run-python/ ; https://github.com/scooter-lacroix/sandbox-mcp | mcp-run-python 0.0.22 on PyPI 2025-12-11 (verified 2026-12-03); sandbox-mcp n.d. |
| T5 | Several plugin repos fixed the same Windows crash in their own Python scripts (stdout/stdin as cp1252 when piped): melodic-software, digitalsamba video toolkit, Agulhas cache guard, mem0 plugin. | Confirms the encoding rule belongs in the skill's script template (`sys.stdout.reconfigure(encoding="utf-8")`, explicit `encoding=` on open, UTF-8 stdin). | https://github.com/Agulhas-Labs/claude-plugins/issues/10 ; https://github.com/mem0ai/mem0/issues/7549 (search result only) | n.d. |
| P7 | Agent-suggested package names can be hallucinated and squatted ("slopsquatting"). | Before installing a package an agent named, verify it on PyPI; prefer stdlib. | https://en.wikipedia.org/wiki/Slopsquatting (search result only) | n.d. |
