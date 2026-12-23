"""Run one eval case with and without the plugin and print per-run evidence.

Usage: py -3.14 run_case.py CASE_ID [--runs N] [--model sonnet] [--out DIR]

Each run copies the case fixture into a fresh temp dir, runs `claude -p` there
(stream-json trace), and records: skill fired, .py Write, failed tool calls,
answer regex, summary.json check, cost and duration. Traces go to --out
(default: <repo>/evals-results/<case>), which is gitignored.
"""
import argparse, json, re, shutil, statistics, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def run_once(case, arm, model, out, n):
    work = Path(tempfile.mkdtemp(prefix=f"pw-{case['id']}-{arm}-"))
    if case.get("fixture"):
        shutil.copytree(HERE / "fixtures" / case["fixture"], work, dirs_exist_ok=True)
    cmd = [shutil.which("claude") or "claude", "-p", case["prompt"], "--model", model,
           "--output-format", "stream-json", "--verbose",
           "--max-turns", str(case.get("max_turns", 12)),
           "--allowedTools", ",".join(case.get("tools", []) + ["Skill", "Read"])]
    if arm == "with":
        cmd += ["--plugin-dir", str(REPO)]
    p = subprocess.run(cmd, cwd=work, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=600)
    (out / f"{arm}-{n}.jsonl").write_text(p.stdout, encoding="utf-8")
    fired = wrote_py = False
    failed = 0
    answer, cost, secs = "", None, None
    for line in p.stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        content = (ev.get("message") or {}).get("content") or []
        for blk in content if isinstance(content, list) else []:
            if blk.get("type") == "tool_use":
                inp = json.dumps(blk.get("input", {}))
                if blk["name"] == "Skill" and "pythonwright" in inp:
                    fired = True
                if blk["name"] == "Write" and re.search(r"\.py\"", inp):
                    wrote_py = True
            if blk.get("type") == "tool_result" and blk.get("is_error"):
                failed += 1
        if ev.get("type") == "result":
            answer = ev.get("result") or ""
            cost, secs = ev.get("total_cost_usd"), (ev.get("duration_ms") or 0) / 1000
    summary_ok = None
    sj = work / "summary.json"
    if "summary.json" in case["prompt"]:
        try:
            d = json.loads(sj.read_text(encoding="utf-8"))
            def pick(word):
                return next(float(v) for k, v in d.items() if word in k.lower())
            summary_ok = (pick("count") == 16 and abs(pick("mean") - 68.625) < 0.01
                          and pick("max") == 83)
        except (OSError, ValueError, AttributeError, TypeError, StopIteration):
            summary_ok = False
    return {"arm": arm, "fired": fired, "py": wrote_py, "failed": failed,
            "answer16": bool(re.search(r"\b16\b", answer)), "summary": summary_ok,
            "cost": cost, "secs": secs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--out")
    a = ap.parse_args()
    cases = json.loads((HERE / "evals.json").read_text(encoding="utf-8"))
    cases = cases if isinstance(cases, list) else cases.get("evals") or cases.get("cases")
    case = next(c for c in cases if c["id"] == a.case)
    out = Path(a.out) if a.out else REPO / "evals-results" / a.case
    out.mkdir(parents=True, exist_ok=True)
    rows = [run_once(case, arm, a.model, out, n) for n in range(a.runs) for arm in ("with", "without")]
    (out / "rows.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    for arm in ("with", "without"):
        r = [x for x in rows if x["arm"] == arm]
        mean = lambda k: statistics.mean(x[k] or 0 for x in r)
        print(f"{arm:8} fired {sum(x['fired'] for x in r)}/{len(r)}  py {sum(x['py'] for x in r)}/{len(r)}"
              f"  summary {sum(bool(x['summary']) for x in r)}/{len(r)}  answer {sum(x['answer16'] for x in r)}/{len(r)}"
              f"  failed {mean('failed'):.1f}  ${mean('cost'):.2f}  {mean('secs'):.0f}s")


if __name__ == "__main__":
    sys.exit(main())
