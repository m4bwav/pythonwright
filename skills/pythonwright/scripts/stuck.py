# harvestwright: python-debugging-for-ai-machine-learning https://doi.org/10.1007/978-1-4842-9745-2 tier - 2026-12-31
"""stuck.py SECONDS COMMAND...: run a command with a time limit and say where its Python programs stood when time ran out.

    python stuck.py 90 python report.py --all
    python stuck.py 60 python -m unittest tests.test_sync

Use it in place of `timeout 90 python ...`. Output goes straight through and unbuffered, so nothing printed is lost at the limit. A command
that ends in time gives its own exit code and not a word more. At the limit everything it started is ended, exit code 124, and stderr says for
each thread of each Python in the tree: the lines of your code it was in, and in how many of the last looks it stood on the same line. The same
line every time: it hangs there (a lock, a socket, input) or one long call is running. Several lines in turn: it is slow, and that is where
the time goes.

Needs Python 3.9+, nothing to install, no change to the program. Silent about a Python started with -I, -E or -S, and about native code inside
a call (the line that made the call is shown). A program that sets faulthandler.dump_traceback_later itself, as pytest does with
faulthandler_timeout, takes the looks over.
"""
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_limited import run_limited  # noqa: E402

LOOKS = 20  # over the whole limit
# Runs in every Python of the tree before the program does. The looks come from a C thread, so a lock or a long native call does not stop them.
HOOK = '''\
import sys
def _stuck():
    import faulthandler, json, os, time
    every, last = float(os.environ["STUCK_EVERY"]), [time.monotonic()]
    def look():
        f = open(os.path.join(os.environ["STUCK_DIR"], "%d.txt" % os.getpid()), "w", encoding="utf-8", errors="replace")
        f.write(json.dumps([time.time(), " ".join(getattr(sys, "orig_argv", [sys.executable]))[:300], os.path.dirname(os.__file__)]) + "\\n")
        f.flush()
        faulthandler._stuck_file, last[0] = f, time.monotonic()
        faulthandler.dump_traceback_later(every, repeat=True, file=f)
    look()
    # The thread that looks does not live on in a forked child, and the child would wait for it without end: so it stops before each fork.
    # A parent that forks all the time would never be looked at; when a look is due, it is taken here.
    def after():
        f = faulthandler._stuck_file
        if time.monotonic() - last[0] > every:
            f.write("Timeout (fork)\\n")
            f.flush()
            faulthandler.dump_traceback(file=f)
            last[0] = time.monotonic()
        faulthandler.dump_traceback_later(every, repeat=True, file=f)
    if hasattr(os, "register_at_fork"):
        os.register_at_fork(before=faulthandler.cancel_dump_traceback_later, after_in_parent=after, after_in_child=look)
try:
    _stuck()
except Exception:
    pass
# the interpreter's own sitecustomize, which this file hides
import os
_here = os.path.normcase(os.path.dirname(os.path.abspath(__file__)))
sys.path[:] = [p for p in sys.path if os.path.normcase(os.path.abspath(p)) != _here]
_me = sys.modules.pop("sitecustomize")
try:
    import sitecustomize
except ImportError:
    sys.modules["sitecustomize"] = _me
'''
FRAME = re.compile(r'  File "(.*)", line (\d+|\?\?\?) in (.*)')
ESCAPE = re.compile(r"\\(?:x([0-9a-f]{2})|u([0-9a-f]{4})|U(000[0-9a-f]{5}))")
HOOK_FILE = re.compile(r"[\\/]stuck[^\\/]*[\\/]hook[\\/]sitecustomize\.py\"")
NOT_YOURS = re.compile(r"[\\/](?:site|dist)-packages[\\/]|^<(?:frozen|string>)")


def plain(name):
    """faulthandler writes é as \\xe9 and leaves the backslashes of a Windows path alone, so the file system has to say which one it is."""
    if ESCAPE.search(name) and not os.path.exists(name):
        real = ESCAPE.sub(lambda m: chr(int(m[1] or m[2] or m[3], 16)), name)
        return real if os.path.exists(real) else name
    return name


def looks(text):
    """The command line, and for each look {thread id: [(file, line, function), ...]}, innermost call first."""
    head, _, rest = text.partition("\n")
    out = []
    for block in re.split(r"^Timeout \(.*\n", rest, flags=re.M)[1:]:
        threads, now = {}, None
        for line in block.splitlines():
            m = re.match(r"(?:Current t|T)hread 0x([0-9a-f]+)(?: \[(.*?)\])?", line)
            if m:
                now = threads.setdefault((m[1], m[2] or ""), [])
            elif now is not None and FRAME.match(line) and not HOOK_FILE.search(line):
                f = FRAME.match(line).groups()
                f = (plain(f[0]), *f[1:])
                if f[1] != "???" or f[0].endswith(".py"):  # a forked child can end in a frame without a file
                    now.append(f)
        out.append(threads)
    return head, out[:-1] if len(out) > 2 else out  # the end can fall into the last look and cut it short


def yours(frames, lib):
    """The calls in the program's own files; the innermost one when there is none."""
    return [f for f in frames if not NOT_YOURS.search(f[0]) and not os.path.normcase(f[0]).startswith(lib)] or list(frames[:1])


def thread_lines(names, frames, over_time, lib):
    inner, mine = frames[0], yours(frames, lib)
    out = [f"  {', '.join(sorted(set(names) - {''})[:4]) or 'thread'}" + (f" ({len(names)} threads)" if len(names) > 1 else "") + ":"]
    out += [f"    {f[0]}:{f[1]} in {f[2]}" for f in ([inner] if inner not in mine else []) + mine[:12]]
    seen = [yours(f, lib)[0] for f in over_time if f]
    same = next((i for i, f in enumerate(reversed(seen)) if f != seen[-1]), len(seen))
    if same >= max(3, len(seen) / 2):
        out.append(f"    on {Path(mine[0][0]).name}:{mine[0][1]} in the last {same} of {len(seen)} looks: it hangs there, or all the time goes there")
    elif len(seen) > 1:
        top = collections.Counter(seen).most_common(4)
        out.append(f"    it moves; of {len(seen)} looks: " + ", ".join(f"{Path(f[0]).name}:{f[1]} in {f[2]} ({n})" for f, n in top))
    return out


def report(folder, out):
    alike = {}  # processes that stand in the same places, as the idle workers of a pool do, are told once
    for p in folder.glob("*.txt"):
        head, all_looks = looks(p.read_text(encoding="utf-8", errors="replace"))
        if not all_looks:
            continue
        began, cmd, lib = json.loads(head)
        lib, groups = os.path.normcase(lib) + os.sep, collections.defaultdict(list)
        for key, frames in all_looks[-1].items():
            if frames:
                groups[tuple(frames[:40])].append(key)
        lines = [x for frames, keys in groups.items()
                 for x in thread_lines([k[1] for k in keys], frames, [t.get(keys[0]) for t in all_looks], lib)]
        place = tuple(sorted(groups))
        first = alike.setdefault(place, [began, cmd, lines, []])
        first[3].append(p.stem)
        if began < first[0]:
            first[:3] = began, cmd, lines
    for began, cmd, lines, pids in sorted(alike.values(), key=lambda x: x[0]):
        print("\npid " + ", ".join(pids[:6]) + (f" and {len(pids) - 6} more" if len(pids) > 6 else "") + f": {cmd}", *lines, sep="\n", file=out)
    if not alike:
        print("no Python of it could be looked at: it is none, runs with -I, -E or -S, or ended before the first look", file=out)


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if a else 2
    try:
        limit = float(a[0])
    except ValueError:
        limit = 0
    if not 0 < limit <= 86400 or len(a) < 2:
        print("usage: stuck.py SECONDS COMMAND...  (seconds: above 0, at most 86400)", file=sys.stderr)
        return 2
    cmd = [shutil.which(a[1]) or a[1], *a[2:]]
    with tempfile.TemporaryDirectory(prefix="stuck", ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory(prefix="stuck") as d:
        d = Path(d)
        (d / "hook").mkdir()
        (d / "hook" / "sitecustomize.py").write_text(HOOK, encoding="utf-8")
        path = os.pathsep.join(x for x in (str(d / "hook"), os.environ.get("PYTHONPATH")) if x)
        env = {**os.environ, "PYTHONPATH": path, "PYTHONUNBUFFERED": "1", "STUCK_DIR": str(d), "STUCK_EVERY": str(max(0.05, limit / (LOOKS + 0.5)))}
        try:
            return run_limited(cmd, limit, stdin=None, env=env).returncode
        except subprocess.TimeoutExpired:
            sys.stdout.flush()
            print(f"\nstuck.py: ended after {limit:g} s", file=sys.stderr)
            report(d, sys.stderr)
            return 124
        except OSError as e:
            print(f"stuck.py: cannot start {a[1]}: {e}", file=sys.stderr)
            return 127


if __name__ == "__main__":
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")
    sys.exit(main())
