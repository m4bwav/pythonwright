#!/usr/bin/env python3
"""Mine agent transcripts for Python failures. Stdlib only.

Usage: mine.py [--root DIR] [--slugs a,b] [--since YYYY-MM-DD] [--out FILE] [--examples N]
Reads <root>/<slug>/**/*.jsonl (Claude Code transcripts). Pairs Bash/PowerShell tool
calls that run python/py/pytest/pip/uv/ruff/mypy/pyright with their results and records
failures: tracebacks (exception class), known error messages, nonzero exits.
Also counts short user messages that correct Python work. Writes JSON: counts + examples.
Never point --root at AppData.
"""
import argparse
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

PY_CMD = re.compile(r'(?:^|[\s;&|(`"\'/\\])(python3?|py|pytest|pip3?|uv|uvx|ruff|mypy|pyright)(?:\.exe)?(?=[\s"\']|$)', re.I)
EXC = re.compile(r'^(?:[\w.]+\.)?([A-Z]\w*(?:Error|Exception|Exit|Interrupt))(?::\s*(.*))?$', re.M)
EXIT = re.compile(r'Exit code (\d+)')
CORRECT = re.compile(r"\b(no,|don'?t|stop|wrong|instead|actually|never|I told you)\b", re.I)
PYWORD = re.compile(r'\b(python|pip|uv|venv|pytest|traceback)\b|\.py\b', re.I)
KNOWN = ("no module named", "command not found", "is not recognized", "resolutionimpossible",
         "externally-managed-environment", "unicodeencodeerror", "unicodedecodeerror",
         "permission denied", "syntaxerror", "can't open file", "no such file", "hook error",
         "timed out", "was blocked", "denied")


def text_of(c):
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(text_of(x.get("text", x.get("content", ""))) if isinstance(x, dict) else str(x) for x in c)
    return ""


def classify(out):
    m = EXC.findall(out)
    if "Traceback (most recent call last)" in out and m:
        name, msg = m[-1]
        return "traceback:" + name, (msg or "")[:160]
    low = out.lower()
    for key in KNOWN:
        if key in low:
            return "msg:" + key, ""
    if m:
        return "exc:" + m[-1][0], (m[-1][1] or "")[:160]
    e = EXIT.search(out)
    return "exit:" + (e.group(1) if e else "?"), ""


def mine_file(path, root, since, st, ex, nex):
    pending = {}
    try:
        fh = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return
    rel = os.path.relpath(path, root)
    with fh:
        for line in fh:
            if '"tool_use"' not in line and '"tool_result"' not in line and '"user"' not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            ts = d.get("timestamp", "")
            if since and ts and ts[:10] < since:
                continue
            content = (d.get("message") or {}).get("content")
            if d.get("type") == "assistant" and isinstance(content, list):
                for c in content:
                    if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") in ("Bash", "PowerShell"):
                        cmd = (c.get("input") or {}).get("command", "") or ""
                        m = PY_CMD.search(cmd)
                        if m:
                            pending[c.get("id")] = (m.group(1).lower(), c.get("name"), cmd)
            elif d.get("type") == "user":
                if isinstance(content, list):
                    for c in content:
                        if not isinstance(c, dict) or c.get("type") != "tool_result":
                            continue
                        p = pending.pop(c.get("tool_use_id"), None)
                        if not p:
                            continue
                        tool, shell, cmd = p
                        st["calls"][tool] += 1
                        st["shell"][shell] += 1
                        out = text_of(c.get("content"))
                        if c.get("is_error") or "Traceback (most recent call last)" in out:
                            cls, detail = classify(out)
                            st["fail"][tool] += 1
                            st["classes"][cls] += 1
                            st["files_per_class"][cls].add(rel)
                            if len(ex[cls]) < nex:
                                ex[cls].append({"file": rel, "ts": ts, "shell": shell, "cmd": cmd[:300],
                                                "detail": detail, "tail": out[-500:]})
                elif isinstance(content, str) and not d.get("isMeta"):
                    s = content.strip()
                    if s and not s.startswith("<") and len(s) < 1500 and CORRECT.search(s) and PYWORD.search(s):
                        st["corrections"] += 1
                        if len(ex["user-correction"]) < nex * 4:
                            ex["user-correction"].append({"file": rel, "ts": ts, "text": s[:400]})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.expanduser("~/.claude/projects"))
    ap.add_argument("--slugs", default="", help="comma list; default all")
    ap.add_argument("--slug-file", default="", help="file with one slug per line")
    ap.add_argument("--since", default="")
    ap.add_argument("--out", default="-")
    ap.add_argument("--examples", type=int, default=5)
    a = ap.parse_args()
    slugs = [s for s in a.slugs.split(",") if s]
    if a.slug_file:
        with open(a.slug_file, encoding="utf-8") as f:
            slugs += [x.strip() for x in f if x.strip()]
    if not slugs:
        slugs = sorted(os.listdir(a.root))
    st = {"calls": Counter(), "shell": Counter(), "fail": Counter(), "classes": Counter(),
          "files_per_class": defaultdict(set), "corrections": 0}
    ex = defaultdict(list)
    files = 0
    for s in slugs:
        for f in glob.glob(os.path.join(a.root, s, "**", "*.jsonl"), recursive=True):
            files += 1
            mine_file(f, a.root, a.since, st, ex, a.examples)
    res = {"slugs": len(slugs), "files": files, "calls": dict(st["calls"]), "shell": dict(st["shell"]),
           "failures": dict(st["fail"]), "corrections": st["corrections"],
           "classes": {k: {"n": v, "sessions": len(st["files_per_class"][k])} for k, v in st["classes"].most_common()},
           "examples": ex}
    data = json.dumps(res, indent=1, ensure_ascii=False)
    if a.out == "-":
        sys.stdout.write(data + "\n")
    else:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(data)
        print(json.dumps({"out": a.out, "files": files, "calls": sum(st["calls"].values()),
                          "failures": sum(st["fail"].values()), "classes": len(st["classes"]),
                          "corrections": st["corrections"]}))


if __name__ == "__main__":
    main()
