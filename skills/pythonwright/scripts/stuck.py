# harvestwright: python-debugging-for-ai-machine-learning https://doi.org/10.1007/978-1-4842-9745-2 tier - 2026-12-31
"""stuck.py SECONDS COMMAND...: run a command with a time limit and say where its Python programs stood when time ran out.

    python stuck.py 90 python report.py --all
    python stuck.py 60 python -m unittest tests.test_sync

Use it in place of `timeout 90 python ...`. Output goes straight through and unbuffered, so nothing printed is lost at the limit. A command
that ends in time gives its own exit code and not a word more. At the limit everything it started is ended, exit code 124, and stderr says for
each thread of each Python in the tree: the lines of your code it was in, and in how many of the last looks it stood on the same line. The same
line every time: it hangs there (a lock, a socket, input) or one long call is running. Several lines in turn: it is slow, and that is where
the time goes.

Needs Python 3.9+, nothing to install, no change to the program, which gets one more thread. Silent about a Python started with -I, -E or -S,
about native code inside a call (the line that made the call is shown), and about what an interpreter does after its atexit functions.
"""
import ast
import collections
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_limited import run_limited  # noqa: E402

LOOKS = 20  # over the whole limit
# Runs in every Python of the tree before the program does. A thread of its own takes the looks. faulthandler's timer, which reads the stacks of
# running threads and so ends a busy program with a segmentation fault (in every second run of 4 s with 20 looks), steps in only when that
# thread has not had its turn for a second or more: then a native call holds the interpreter, and nothing moves.
HOOK = '''\
import sys
def _stuck():
    import _thread, atexit, faulthandler, os, time
    every, arm, disarm = float(os.environ["STUCK_EVERY"]), faulthandler.dump_traceback_later, faulthandler.cancel_dump_traceback_later
    class s: f = forks = 0; theirs = False; last = time.monotonic(); stop = gone = tid = None
    # A bare number, for a file object left open warns under -X dev. And a high one: a program that closes all it inherited, as a daemon does,
    # would get a low number for its next file, and the looks would go into that.
    def begin():
        if s.f >= 240:  # in a forked child: the parent's
            try:
                os.close(s.f)
            except OSError:
                pass
        s.f = os.open(os.path.join(os.environ["STUCK_DIR"], "%d.txt" % os.getpid()), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        for n in 1000, 240:
            try:
                os.fstat(n)
            except OSError:
                try:
                    low, s.f = s.f, os.dup2(s.f, n, inheritable=False)
                    os.close(low)
                    break
                except OSError:  # above the limit of open files
                    pass
        put(repr([time.time(), " ".join(getattr(sys, "orig_argv", [sys.executable]))[:300], os.path.dirname(os.__file__)]) + "\\n")
        s.forks, s.last = 0, time.monotonic()
        start()
    def put(text):
        os.write(s.f, text.encode("utf-8", "replace"))
    def look():
        s.last, stacks = time.monotonic(), []
        for ident, frame in sys._current_frames().items():
            if ident != s.ident:
                stacks.append((ident, []))
                while frame and len(stacks[-1][1]) < 100:
                    stacks[-1][1].append((frame.f_code, frame.f_lineno))
                    frame = frame.f_back
        frame = None
        known = getattr(sys.modules.get("threading"), "_active", {})
        text = ["Timeout (look)"]
        for ident, frames in stacks:
            text.append("Thread 0x%x [%s] (most recent call first):" % (ident, getattr(known.get(ident), "name", "")))
            text += ['  File "%s", line %s in %s' % (c.co_filename, n or "???", c.co_name) for c, n in frames]
        put("\\n".join(text) + "\\n")
    def watch(stop, gone):
        s.ident, s.tid = _thread.get_ident(), getattr(_thread, "get_native_id", int)()
        try:
            while True:
                if not s.theirs:
                    arm(every + max(every, 1), repeat=True, file=s.f)
                if stop.acquire(timeout=every):
                    break
                look()
        except Exception:  # the program closed the file
            pass
        finally:
            if not s.theirs:
                disarm()
            gone.release()
    def start():
        s.stop, s.gone = _thread.allocate_lock(), _thread.allocate_lock()
        s.stop.acquire()
        s.gone.acquire()
        _thread.start_new_thread(watch, (s.stop, s.gone))
    def end():
        stop, s.stop = s.stop, None
        if stop:
            stop.release()
            s.gone.acquire(timeout=2)
            for _ in range(100):  # Python warns when it forks with a second thread, and the thread is still there for a moment
                if not os.path.exists("/proc/self/task/%s" % s.tid):
                    break
                time.sleep(.0001)
    # A thread does not live on in a forked child, so it stops before each fork. A parent that forks all the time would never be looked at; when
    # a look is due, it is taken here.
    def before():
        s.forks += 1
        end()
    def after():
        s.forks -= 1
        if not s.forks:
            if time.monotonic() - s.last > every:
                s.ident = 0
                look()
            start()
    # the timer is the program's when it wants it
    def dump_traceback_later(*a, **k):
        s.theirs = True
        return arm(*a, **k)
    def cancel_dump_traceback_later():
        if s.theirs:
            s.theirs = False
            disarm()
    faulthandler.dump_traceback_later, faulthandler.cancel_dump_traceback_later = dump_traceback_later, cancel_dump_traceback_later
    def child():
        s.stop = None
        try:
            begin()
        except OSError:  # the run it belonged to is over
            s.forks = 1 << 30
    def leave():
        end()
        os.ftruncate(s.f, 0)  # it ended by itself, so it is not what hangs
    begin()
    atexit.register(leave)
    if hasattr(os, "register_at_fork"):
        os.register_at_fork(before=before, after_in_parent=after, after_in_child=child)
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


def report(folder, out, stale=1e9):
    alike = {}  # processes that stand in the same places, as the idle workers of a pool do, are told once
    for p in folder.glob("*.txt"):
        head, all_looks = looks(p.read_text(encoding="utf-8", errors="replace"))
        if not all_looks or time.time() - p.stat().st_mtime > stale:  # the second: it was ended before the limit
            continue
        began, cmd, lib = ast.literal_eval(head)
        lib, groups = os.path.normcase(lib) + os.sep, collections.defaultdict(list)
        for key, frames in all_looks[-1].items():
            if frames:
                groups[tuple(frames[:40])].append(key)
        lines = [x for frames, keys in groups.items()
                 for x in thread_lines([k[1] for k in keys], frames, [next((f for k, f in t.items() if k[0] == keys[0][0]), None) for t in all_looks], lib)]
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
        every = max(0.05, limit / (LOOKS + 0.5))
        env = {**os.environ, "PYTHONPATH": path, "PYTHONUNBUFFERED": "1", "STUCK_DIR": str(d), "STUCK_EVERY": str(every)}
        try:
            return run_limited(cmd, limit, stdin=None, env=env).returncode
        except subprocess.TimeoutExpired:
            sys.stdout.flush()
            print(f"\nstuck.py: ended after {limit:g} s", file=sys.stderr)
            report(d, sys.stderr, 3 * every + 5)
            return 124
        except OSError as e:
            print(f"stuck.py: cannot start {a[1]}: {e}", file=sys.stderr)
            return 127


if __name__ == "__main__":
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")
    sys.exit(main())
