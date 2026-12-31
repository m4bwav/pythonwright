#!/usr/bin/env python3
"""pythonwright runtime guards for agent hooks. Stdlib only, quiet when nothing is wrong.

  pyguard.py pre    PreToolUse Bash|PowerShell: refuse `python3` where it is the Windows Store stub;
                    warn about Git Bash paths inside Python code on Windows, and about an encoding
                    variable set for `python -I`, which ignores it.
                    A `bash -n` check for the 305 'unexpected EOF' failures was tried and dropped:
                    the commands parse cleanly offline, the error comes from how the harness runs them.
  pyguard.py post   PostToolUse Bash|PowerShell: after a failure, add the fix for cp1252
                    UnicodeEncodeError and say which interpreter has a missing module
  pyguard.py edit   PostToolUse Write|Edit on *.py: syntax check (ruff if on PATH, else compile)

Each class comes from the tier 0 transcript evidence (ai-docs/notes/evidence-summary.md).
Reads the hook event as JSON on stdin; prints hook JSON on stdout; always exits 0.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

WIN = os.name == "nt"
CMD_POS = r'(?:^|[;&|(\n`]|\$\()\s*(?:\w+=\S*\s+)*(?:(?:sudo|time|exec|xargs|uv run)\s+)*'
PY_CALL = re.compile(CMD_POS + r'"?(?:[\w:./\\-]*[/\\])?(python3?|py)(?:\.exe)?"?(?=\s|$)', re.I)
PY3 = re.compile(CMD_POS + r'python3(?:\.exe)?(?=\s|$)', re.I)
DASH_C = re.compile(r'\b(?:python3?|py)(?:\.exe)?(?:\s+-3(?:\.\d+)?)?(?:\s+-[A-Za-z]+)*\s+-c\s+(["\'])(.*?)(?<!\\)\1', re.S)
# `python3 x || python x`, `py -3 x || python3 x`: either order copes with the stub
FALLBACK = re.compile(r'\|\|\s*"?(?:python|py)(?:\.exe)?"?\s|\b(?:python|py)(?:\.exe)?\s[^\n]*\|\|\s*python3', re.I)
REMOTE = re.compile(r'\b(?:wsl(?:\.exe)?|ssh|docker|podman)\s')  # python there is not this machine's
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n(.*?)(?:\n\2[ \t]*(?=\n|$)|\Z)", re.S)
# `python - < /dev/null`, a bare `python`, `python -i x.py`: an agent's shell has the null device for input, and that counts
# as a terminal on Windows, so the prompt starts instead of reading an empty program. Repaired in 3.14.11 and 3.15.0.
NO_PROGRAM = re.compile(CMD_POS + r'''(?:(?:then|do|else|nohup|env(?:\s+(?:-u\s+\w+|\w+=\S*))*|timeout(?:\s+(?!timeout\b)[\w.=-]+){1,5}?)\s+)*"?(?:[\w:./\\-]*[/\\])?(?:python(?:3(?:\.\d+)?)?|py)(?:\.exe)?"?(?=[\s;&|)<>]|$)(?P<args>(?:[ \t]+(?!<)[^\s;&|()<>]+|[ \t]*\d?>>?[ \t]*(?:&\d|[^\s;&|()<>]+)|[ \t]*<<H)*)(?P<null>[ \t]*0?<[ \t]*(?:/dev/null|nul)\b)?(?P<rest>[^\n;&|()]*)''', re.I)
ENCODING_VAR = re.compile(r"\bPYTHON(?:UTF8|IOENCODING)\s*=")
TAKES_WORD = {"-X", "-W", "-Q", "--check-hash-based-pycs"}
MSYS_IN_CODE = re.compile(r'''["'](/tmp(?:/|["'])|/[a-z]/\w)''', re.I)
HERESTRING = re.compile(r"@(['\"])[ \t]*\r?\n.*?\n\1@", re.S)  # PowerShell; an apostrophe inside ends no string
QUOTED = re.compile(r'"(?:\\.|[^"\\])*"|\'[^\']*\'', re.S)


def mask_quotes(text):
    """Blank out quoted strings so `git commit -m "fix; python3 ..."` is not read as a call."""
    text = HERESTRING.sub(lambda m: m.group(1) + " " * (len(m.group(0)) - 2) + m.group(1), text)
    return QUOTED.sub(lambda m: m.group(0)[0] + " " * (len(m.group(0)) - 2) + m.group(0)[-1], text)


def emit(event, **fields):
    sys.stdout.write(json.dumps({"hookSpecificOutput": dict(hookEventName=event, **fields)}))


def deny(reason):
    emit("PreToolUse", permissionDecision="deny", permissionDecisionReason="[pythonwright] " + reason)


def store_stub():
    """python3 is the App Installer alias, not a Store-installed Python (which leaves a package folder)."""
    p = shutil.which("python3") or ""
    if "WindowsApps" not in p:
        return False
    import glob
    return not glob.glob(os.path.join(os.path.dirname(p), "PythonSoftwareFoundation.Python.3*"))


def split_heredocs(cmd):
    """(shell text with heredoc bodies removed, [(line that opens the heredoc, body)])."""
    docs, shell, pos = [], [], 0
    for m in HEREDOC.finditer(cmd):
        line_start = cmd.rfind("\n", 0, m.start()) + 1
        docs.append((cmd[line_start:m.start()] + m.group(3), m.group(4)))
        shell.append(cmd[pos:m.start()] + m.group(3))
        pos = m.end()
    shell.append(cmd[pos:])
    return "\n".join(shell), docs


def listed(before):
    """is the word that follows an entry of an array or a label of `case`, and no command?"""
    case, bracket = before.rfind("case "), max(before.rfind("=("), before.rfind("@("))
    return (bracket >= 0 and "(" not in before[bracket + 2:] and ")" not in before[bracket:]) or (
        case >= 0 and " in" in before[case:] and "esac" not in before[case:])


def no_program(cmd):
    """is a Python started here with no program and nothing to read? (then it shows the prompt)"""
    text = mask_quotes(HEREDOC.sub(lambda m: "<<H" + m.group(3), cmd).replace("\\\n", " "))
    for m in NO_PROGRAM.finditer(text):
        if "<" in m.group("rest") or "PYTHON_BASIC_REPL=" in m.group(0):  # the last redirection wins
            continue
        if not m.group("null") and ("<<H" in m.group("args") or "|" in text[:m.start() + 1].replace("||", "") or "<" in text[m.end():]):
            continue  # a heredoc, a pipe or `done < list` gives it something to read
        if not m.group("args").strip() and not m.group("null") and listed(text[:m.start() + 1]):
            continue
        words = re.sub(r"<<H|\d?>>?[ \t]*(?:&\d|\S+)", " ", m.group("args")).split()
        program, i, prompt = False, 0, False
        while i < len(words) and not program:
            w = words[i]
            if w in TAKES_WORD:
                i += 1
            elif w == "-" or not w.startswith("-") or re.match(r"--\w|-[A-Za-z]*[cmVh?0]", w):
                program = w != "-"
                break
            elif re.match(r"-[A-Za-z]*i", w):
                prompt = True
            i += 1
        if prompt or not program:
            return True
    return False


def isolated_without_utf8(bare):
    """is an encoding variable set for a Python that runs with -I, which ignores every PYTHON* variable? (L-002)"""
    if not ENCODING_VAR.search(bare):
        return False
    for m in PY_CALL.finditer(bare):
        options = []
        for w in re.split(r"[;&|\n]", bare[m.end():m.end() + 300], maxsplit=1)[0].split():
            if not w.startswith("-") and (not options or options[-1] not in TAKES_WORD):
                break
            options.append(w)
        if any(re.fullmatch(r"-[A-Za-z]*I[A-Za-z]*", w) for w in options) and "utf8" not in " ".join(options):
            return True
    return False


def pre_verdict(cmd, win=WIN, stub=None):
    shell, docs = split_heredocs(cmd)
    bare = mask_quotes(shell)
    if win and no_program(cmd):
        return ("deny", "This Python has no program to run and nothing to read, and it would never end: the input of an agent's shell "
                "is the null device, which counts as a terminal on Windows, so Python 3.13 to 3.14.10 start the prompt, which fails "
                "and starts again (about 4 MB of traceback a second). Run a file, `-c`, or `python - <<'EOF'`.")
    if not PY_CALL.search(bare) or REMOTE.search(bare):
        return None
    if win and PY3.search(bare) and not FALLBACK.search(bare) and (store_stub() if stub is None else stub):
        return ("deny", "`python3` on this Windows machine is the Microsoft Store alias stub (exit 49, no output). "
                "Use `python` or `py -3`.")
    code = [m.group(2) for m in DASH_C.finditer(shell)] + [body for opener, body in docs if PY_CALL.search(opener)]
    if win and any(MSYS_IN_CODE.search(c) for c in code):
        # A warning, not a refusal: C:/tmp and D:/tmp exist, so /tmp works when only Python touches the file.
        return ("warn", "Git Bash paths inside Python code: Windows Python reads '/tmp/x' as <current drive>:/tmp/x, "
                "not Git Bash's /tmp (your Temp folder), and '/c/...' not at all. If a shell tool wrote or will read "
                "the file, use a drive path (C:/..., D:/...) or tempfile.gettempdir().")
    if win and isolated_without_utf8(bare):
        return ("warn", "`python -I` ignores PYTHONUTF8 and PYTHONIOENCODING, so its output is still cp1252 here. "
                "Use `python -I -X utf8`.")
    return None


def post_hint(out):
    if re.search(r"^\s*UnicodeEncodeError: 'charmap' codec", out, re.M):  # the error's own line, not a text about it
        return ("cp1252 console: rerun with `PYTHONUTF8=1` (bash) / `$env:PYTHONUTF8=1` (PowerShell) or `python -X utf8` (the only one that works with `-I`); "
                "in scripts you own, call sys.stdout.reconfigure(encoding='utf-8').")
    m = re.search(r"No module named '([\w.]+)'", out)
    if m:
        mod = m.group(1).split(".")[0]
        have = interpreters_with(mod)
        if have:
            return f"Module `{mod}` is importable from: {', '.join(have)}. Run the script with that interpreter."
        return f"No known interpreter has `{mod}`. Ask before installing it (auto mode refuses pip installs)."
    return None


EXC_LINE = re.compile(r'^(?:[\w.]+\.)?([A-Z]\w*(?:Error|Exception))(?::\s*(.*))?$', re.M)


def log_failure(out, cmd, hinted, home=None):
    """Append a Python traceback to the failure log that scripts/learn.py reads at refresh time."""
    if "Traceback (most recent call last)" not in out:
        return None
    hits = EXC_LINE.findall(out)
    if not hits:
        return None
    exc, msg = hits[-1]
    home = home or os.environ.get("PYTHONWRIGHT_HOME") or os.path.join(os.path.expanduser("~"), ".pythonwright")
    os.makedirs(home, exist_ok=True)
    rec = {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "exc": exc, "msg": (msg or "").strip()[:200],
           "cmd": cmd[:200], "hinted": bool(hinted)}
    path = os.path.join(home, "failures.jsonl")
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
    return path


def interpreters(cwd=None):
    seen, out = set(), []
    cands = []
    for venv in (".venv", "venv"):
        base = os.path.join(cwd or os.getcwd(), venv)
        cands.append(os.path.join(base, "Scripts", "python.exe") if WIN else os.path.join(base, "bin", "python"))
    if WIN and shutil.which("py"):
        try:
            r = subprocess.run(["py", "-0p"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=3)
            cands += [ln.split()[-1] for ln in r.stdout.splitlines() if ln.strip().endswith(".exe")]
        except (OSError, subprocess.TimeoutExpired):
            pass
    cands += [shutil.which(n) or "" for n in ("python", "python3")]
    for c in cands:
        if c and os.path.isfile(c) and "WindowsApps" not in c:
            k = os.path.normcase(os.path.realpath(c))
            if k not in seen:
                seen.add(k)
                out.append(c)
    return out


def interpreters_with(mod, budget=8.0):
    """Probe every interpreter at once; whatever has not answered within the budget counts as no."""
    import time
    code = f"import importlib.util,sys;sys.exit(importlib.util.find_spec({mod!r}) is None)"
    procs = []
    for exe in interpreters():
        try:
            procs.append((exe, subprocess.Popen([exe, "-c", code], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)))
        except OSError:
            pass
    end, have = time.monotonic() + budget, []
    for exe, p in procs:
        try:
            if p.wait(timeout=max(0.1, end - time.monotonic())) == 0:
                have.append(exe)
        except subprocess.TimeoutExpired:
            p.kill()
    return have


def edit_problem(path):
    if not path.endswith(".py") or not os.path.isfile(path):
        return None
    ruff = shutil.which("ruff")
    if ruff:
        try:
            r = subprocess.run([ruff, "check", "--select", "E9,F63,F7,F82", "--output-format", "concise", "-q", path], stdin=subprocess.DEVNULL,
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return r.stdout.strip()[:1500] or None
    try:
        with open(path, "rb") as f:
            compile(f.read(), path, "exec")
    except SyntaxError as e:
        return f"{path}:{e.lineno}: SyntaxError: {e.msg}"
    except ValueError:
        return None
    return None


def tool_output(resp):
    if isinstance(resp, str):
        return resp
    if isinstance(resp, dict):
        return "\n".join(str(resp.get(k, "")) for k in ("stdout", "stderr", "output", "content"))
    return str(resp or "")


def main(argv):
    mode = argv[1] if len(argv) > 1 else ""
    try:
        ev = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return 0
    tool = ev.get("tool_name", "")
    inp = ev.get("tool_input") or {}
    if mode == "pre":
        verdict = pre_verdict(inp.get("command", "") or "")
        if verdict and verdict[0] == "deny":
            deny(verdict[1])
        elif verdict:
            emit("PreToolUse", additionalContext="[pythonwright] " + verdict[1])
    elif mode == "post":
        out = tool_output(ev.get("tool_response"))
        hint = post_hint(out)
        try:
            log_failure(out, inp.get("command", "") or "", hint)
        except OSError:
            pass
        if hint:
            emit("PostToolUse", additionalContext="[pythonwright] " + hint)
    elif mode == "edit":
        prob = edit_problem(inp.get("file_path", "") or "")
        if prob:
            emit("PostToolUse", additionalContext="[pythonwright] syntax problem after edit:\n" + prob)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except Exception:
        sys.exit(0)
