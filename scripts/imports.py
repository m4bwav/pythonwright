#!/usr/bin/env python3
"""Count third-party imports across the owner's repos. Stdlib only, Python 3.9+.

Usage: imports.py [--root DIR] [--top N] [--out FILE]
Walks <root>/*/ for *.py (skipping venvs, site-packages, node_modules and .git), parses
each with ast, and counts top-level imported modules that are neither stdlib nor a
module defined inside the same repo. Prints one JSON object: per module, files and repos.
Rerun at refresh time to see which libraries tier 3 research should cover.
"""
import argparse
import ast
import json
import os
import sys
import warnings
from collections import defaultdict

SKIP = {".git", "node_modules", "site-packages", "__pycache__", ".venv", "venv", ".venv_uv",
        "Lib", "python_embeded", "build", "dist", ".tox"}


def py_files(repo):
    for d, dirs, files in os.walk(repo):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".venv")]
        for f in files:
            if f.endswith(".py"):
                yield os.path.join(d, f)


def imports_of(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse(fh.read())
    except (SyntaxError, ValueError):
        return set()
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            mods.add(node.module.split(".")[0])
    return mods


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default="D:/m4bwa/Claude/Projects/Ai")
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--out")
    a = ap.parse_args()
    std = set(sys.stdlib_module_names)
    files, repos = defaultdict(int), defaultdict(set)
    for repo in sorted(os.listdir(a.root)):
        rp = os.path.join(a.root, repo)
        if not os.path.isdir(rp):
            continue
        paths = list(py_files(rp))
        local = {os.path.splitext(os.path.basename(p))[0] for p in paths}
        local |= {os.path.basename(d) for d, _, fs in os.walk(rp) if "__init__.py" in fs}
        for p in paths:
            for m in imports_of(p) - std - local:
                if m.startswith("_"):
                    continue
                files[m] += 1
                repos[m].add(repo)
    ranked = sorted(files, key=lambda m: (-len(repos[m]), -files[m]))[: a.top]
    out = {"ok": True, "root": a.root,
           "modules": [{"module": m, "repos": len(repos[m]), "files": files[m],
                        "repo_names": sorted(repos[m])} for m in ranked]}
    text = json.dumps(out, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
