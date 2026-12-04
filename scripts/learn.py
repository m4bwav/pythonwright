#!/usr/bin/env python3
"""Rank logged Python failures for the refresh's learnings pass. Stdlib only, Python 3.9+.

Usage: learn.py [--log FILE] [--since YYYY-MM-DD] [--min N]
Reads the failure log the post hook writes (~/.pythonwright/failures.jsonl, or
$PYTHONWRIGHT_HOME/failures.jsonl), groups by exception class and the first words of the
message, and marks each group covered when the hook already hinted at it. Uncovered groups
seen at least --min times are candidates for a LEARNINGS.md entry (evergreen-learn) or a
new rule. Prints one JSON object.
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict


def key_of(rec):
    msg = re.sub(r"'[^']*'|\"[^\"]*\"|\d+", "_", rec.get("msg", ""))
    return rec.get("exc", "?") + ": " + " ".join(msg.split()[:6])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    home = os.environ.get("PYTHONWRIGHT_HOME") or os.path.join(os.path.expanduser("~"), ".pythonwright")
    ap.add_argument("--log", default=os.path.join(home, "failures.jsonl"))
    ap.add_argument("--since", default="")
    ap.add_argument("--min", type=int, default=2)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.exists(a.log):
        print(json.dumps({"ok": True, "log": a.log, "records": 0, "candidates": []}))
        return 0
    groups = defaultdict(lambda: {"count": 0, "hinted": 0, "examples": []})
    n = 0
    with open(a.log, encoding="utf-8") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if rec.get("t", "") < a.since:
                continue
            n += 1
            g = groups[key_of(rec)]
            g["count"] += 1
            g["hinted"] += bool(rec.get("hinted"))
            if len(g["examples"]) < 2:
                g["examples"].append(rec.get("cmd", ""))
    cands = [dict(key=k, covered=v["hinted"] == v["count"], **v) for k, v in groups.items()
             if v["count"] >= a.min and v["hinted"] < v["count"]]
    cands.sort(key=lambda c: -c["count"])
    print(json.dumps({"ok": True, "log": a.log, "records": n, "groups": len(groups), "candidates": cands}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
