#!/usr/bin/env python3
"""Find calls that start another program without saying what it reads as standard input. Python 3.9+.

    python child_stdin.py FILE_OR_FOLDER... [--only ffmpeg,ssh]

A program started with `subprocess.run([...])` inherits the standard input of your script. ffmpeg reads key presses from it: in
`while read f; do python tool.py "$f"; done` it eats the rest of the list, and a `q` in there ends the file early with exit code 0.
ssh eats the list the same way. The cure is `stdin=subprocess.DEVNULL` in the call, or `input=...` when the program has to read
something.

Prints one JSON object. "calls" holds file, line, function and command of each such call, "unread" the files that do not parse.
Exit code 1 when either has an entry, so a test can hold the rule. Read-only. A call with `**kwargs` is not listed, because the
input may be in there. In a folder: the Python files git tracks, or all of them outside a repository.
"""
import argparse
import ast
import json
import pathlib
import subprocess
import sys

STARTERS = {
    "subprocess": {"run", "Popen", "call", "check_call", "check_output"},
    "asyncio": {"create_subprocess_exec", "create_subprocess_shell"},
    "run_limited": {"run_limited"},
}
SKIP = {"node_modules", "site-packages", "__pycache__"}


def python_files(path):
    if path.is_file():
        return [path]
    try:
        r = subprocess.run(["git", "-C", str(path), "ls-files", "-z", "--", "*.py"], capture_output=True, stdin=subprocess.DEVNULL)
        if r.returncode == 0:
            return sorted(p for p in (path / n for n in r.stdout.decode("utf-8").split("\0") if n) if p.is_file())
    except FileNotFoundError:  # no git here
        pass
    inside = (p for p in path.rglob("*.py") if p.is_file())
    return sorted(p for p in inside if not any(x in SKIP or x.startswith(".") for x in p.relative_to(path).parts[:-1]))


def silent_calls(source):
    """(line, function around it, command) of every call that starts a program and does not name its standard input."""
    tree = ast.parse(source)
    modules, names, around = {}, set(), {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update({a.asname or a.name: a.name for a in node.names if a.name in STARTERS})
        elif isinstance(node, ast.ImportFrom) and node.module in STARTERS:
            names.update(a.asname or a.name for a in node.names if a.name in STARTERS[node.module])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            around.update({id(n): node.name for n in ast.walk(node)})  # an inner function comes later and wins
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if isinstance(f, ast.Name):
            starts = f.id in names
        else:
            starts = (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name)
                      and f.attr in STARTERS.get(modules.get(f.value.id), ()))
        if not starts or {k.arg for k in node.keywords} & {"stdin", "input", None}:
            continue
        command = " ".join((ast.get_source_segment(source, node.args[0]) or "").split()) if node.args else ""
        yield node.lineno, around.get(id(node), ""), command[:120]


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="List calls that start another program without saying what it reads as standard input.")
    ap.add_argument("paths", nargs="+", type=pathlib.Path, help="Python files or folders")
    ap.add_argument("--only", default="", help="read only files that mention one of these words, for example ffmpeg,ssh")
    a = ap.parse_args(argv)
    missing = [str(p) for p in a.paths if not p.exists()]
    if missing:
        ap.error("not found: " + ", ".join(missing))
    words = [w.strip().lower() for w in a.only.split(",") if w.strip()]
    calls, unread, files = [], [], 0
    for top in a.paths:
        for path in python_files(top):
            source = path.read_text(encoding="utf-8-sig", errors="replace")
            if words and not any(w in source.lower() for w in words):
                continue
            files += 1
            try:
                calls += [{"file": path.as_posix(), "line": n, "function": f, "command": c} for n, f, c in silent_calls(source)]
            except (SyntaxError, ValueError) as e:
                unread.append({"file": path.as_posix(), "error": str(e)})
    ok = not calls and not unread
    out = {"ok": ok, "files": files, "calls": calls, "unread": unread}
    if calls:
        out["fix"] = "add stdin=subprocess.DEVNULL to each call, or input=... when the program has to read something"
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
