#!/usr/bin/env python3
"""Replay mined Python failures through hooks/pyguard.py and count what each guard would have caught.

Usage: replay.py MINED.json   (from: mine.py --examples 100000 --cmd-chars 0 --out MINED.json)
       replay.py --successes [ROOT]   (calls that worked but the pre guard would refuse)
Prints JSON: per guard, failures it would have refused (pre) or annotated (post), with 3 samples each.
Each mode takes about 15 s over the full corpus.
"""
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hooks"))
import pyguard  # noqa: E402

pyguard.interpreters_with = lambda mod: ["(probe skipped in replay)"]


def false_denials(root):
    """Count calls that succeeded but the pre guard would have refused (the cost of a deny)."""
    import glob
    calls, denied, samples = 0, Counter(), defaultdict(list)
    for path in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True):
        pending = {}
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"tool_use"' not in line and '"tool_result"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                for c in (d.get("message") or {}).get("content") or []:
                    if not isinstance(c, dict):
                        continue
                    if c.get("type") == "tool_use" and c.get("name") in ("Bash", "PowerShell"):
                        pending[c.get("id")] = (c["name"], (c.get("input") or {}).get("command", "") or "")
                    elif c.get("type") == "tool_result" and c.get("tool_use_id") in pending:
                        shell, cmd = pending.pop(c["tool_use_id"])
                        if c.get("is_error"):
                            continue
                        calls += 1
                        v = pyguard.pre_verdict(cmd, win=True, stub=True)
                        if v:
                            key = v[0] + ":" + v[1].split(" ")[0]
                            denied[key] += 1
                            if len(samples[key]) < 5:
                                samples[key].append(cmd[:200])
    print(json.dumps({"successful_calls": calls, "would_flag": dict(denied), "samples": samples},
                     indent=1, ensure_ascii=False))


def main():
    if sys.argv[1] == "--successes":
        return false_denials(sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser("~/.claude/projects"))
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    hits, samples, total = Counter(), defaultdict(list), 0
    for cls, exs in data["examples"].items():
        for e in exs:
            total += 1
            pre = pyguard.pre_verdict(e["cmd"], win=True, stub=True)
            post = pyguard.post_hint(e["tail"])
            key = ("pre-" + pre[0] + ":" + pre[1].split(" ")[0]) if pre else ("post:" + post.split(":")[0][:30]) if post else None
            if key:
                hits[key] += 1
                if len(samples[key]) < 3:
                    samples[key].append({"cls": cls, "cmd": e["cmd"][:160]})
    print(json.dumps({"failures": total, "caught": sum(hits.values()), "by_guard": dict(hits.most_common()),
                      "samples": samples}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
