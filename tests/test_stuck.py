import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "skills" / "pythonwright" / "scripts" / "stuck.py"
sys.path.insert(0, str(SCRIPT.parent))
import stuck  # noqa: E402

DEADLOCK = """import threading, time
a, b = threading.Lock(), threading.Lock()
def one():
    with a:
        time.sleep(.3)
        with b: pass  # line 6
def two():
    with b:
        time.sleep(.3)
        with a: pass  # line 10
ts = [threading.Thread(target=f) for f in (one, two)]
[t.start() for t in ts]
print("before the hang")
[t.join() for t in ts]
"""


class Stuck(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = pathlib.Path(d.name)

    def file(self, name, text):
        p = self.dir / name
        p.parent.mkdir(exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return str(p)

    def run_it(self, seconds, *cmd, **kw):
        t = time.monotonic()
        r = subprocess.run([sys.executable, str(SCRIPT), str(seconds), *cmd], capture_output=True, text=True, timeout=60, **kw)
        self.assertNotIn("Traceback", r.stderr)
        self.assertNotIn("sitecustomize", r.stderr)
        return r, time.monotonic() - t

    def test_names_both_lines_of_a_deadlock(self):
        r, took = self.run_it(3, sys.executable, self.file("d.py", DEADLOCK))
        self.assertEqual(r.returncode, 124)
        self.assertLess(took, 10)
        self.assertEqual(r.stdout.strip(), "before the hang")  # printed text is not lost, though stdout is a pipe
        for line in ("d.py:6 in one", "d.py:10 in two", "on d.py:6 in the last", "on d.py:10 in the last"):
            self.assertIn(line, r.stderr)

    def test_a_slow_program_moves(self):
        r, _ = self.run_it(3, sys.executable, self.file("s.py", "import time\ndef f():\n" + "    time.sleep(.09)\n" * 9 + "while True: f()\n"))
        self.assertIn("it moves; of ", r.stderr)
        self.assertNotIn("it hangs there", r.stderr)

    def test_looks_into_a_child_and_into_a_folder_called_lib(self):
        self.file("lib/helper.py", "import queue\ndef wait():\n    queue.Queue().get()\n")
        child = self.file("c.py", "import sys; sys.path.insert(0, 'lib')\nimport helper\nhelper.wait()\n")
        r, _ = self.run_it(3, sys.executable, self.file("p.py", f"import subprocess, sys\nsubprocess.run([sys.executable, {child!r}])\n"), cwd=self.dir)
        self.assertEqual(r.stderr.count("\npid "), 2)
        self.assertLess(r.stderr.index("p.py:2 in <module>"), r.stderr.index("helper.py:3 in wait"))
        self.assertIn("c.py:3 in <module>", r.stderr)
        self.assertIn("on helper.py:3 in the last", r.stderr)  # the wait itself is a line of the library, and it is shown above it
        self.assertRegex(r.stderr, r"threading\.py:\d+ in wait\n .*helper\.py:3")

    def test_a_pool_with_one_worker_that_hangs(self):
        r, _ = self.run_it(4, sys.executable, self.file("pool.py", """import multiprocessing as mp, socket
def f(x):
    if x == 3:
        s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(); s.accept()
    return x
if __name__ == "__main__":
    with mp.Pool(3) as p: print(p.map(f, range(6), 1))
"""))
        self.assertIn("pool.py:4 in f", r.stderr)
        self.assertIn("pool.py:7 in <module>", r.stderr)

    @unittest.skipUnless(hasattr(os, "fork"), "no fork here")
    def test_a_forked_child_has_looks_of_its_own(self):
        r, _ = self.run_it(3, sys.executable, "-W", "ignore", self.file("k.py", "import os, time\nif os.fork() == 0:\n    time.sleep(30)\nos.wait()\n"))
        self.assertIn("k.py:3 in <module>", r.stderr)
        self.assertIn("k.py:4 in <module>", r.stderr)

    @unittest.skipUnless(hasattr(os, "fork"), "no fork here")
    def test_a_program_that_forks_goes_on_and_is_looked_at(self):
        many = "import os, time\nfor i in range(10000):\n    p = os.fork()\n    if p == 0: os._exit(0)\n    os.waitpid(p, 0)\n    time.sleep(.01)\n"
        r, _ = self.run_it(3, sys.executable, "-W", "ignore", self.file("k.py", many))
        self.assertIn("k.py:3 in <module>", r.stderr)
        r, took = self.run_it(30, sys.executable, "-W", "ignore", self.file("k.py", many.replace("10000", "20")))
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertLess(took, 10)

    def test_a_name_that_is_not_ascii(self):
        r, _ = self.run_it(3, sys.executable, self.file("caf\u00e9/d\u00e9.py", DEADLOCK), encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        self.assertIn("caf\u00e9", r.stderr)
        self.assertIn("on d\u00e9.py:6 in the last", r.stderr)

    def test_in_time_it_is_not_there(self):
        r, _ = self.run_it(30, sys.executable, "-c", "import sys; print(input()); print([p for p in sys.path if 'stuck' in p]); sys.exit(3)", input="a b\n")
        self.assertEqual((r.returncode, r.stdout.split("\n")[:2], r.stderr), (3, ["a b", "[]"], ""))

    def test_nothing_goes_into_a_file_of_a_program_that_closed_all_it_inherited(self):
        self.run_it(3, sys.executable, self.file("daemon.py", """import os, time
os.closerange(3, 200)
with open("data.csv", "w") as f:
    for i in range(1000):
        print("row", file=f, flush=True)
        time.sleep(.05)
"""), cwd=self.dir)
        self.assertEqual(set((self.dir / "data.csv").read_text().split()), {"row"})

    def test_silent_with_warnings_on(self):
        r, _ = self.run_it(30, sys.executable, "-X", "dev", "-W", "error", "-c", "print(1)")
        self.assertEqual((r.returncode, r.stdout.strip(), r.stderr), (0, "1", ""))

    def test_a_busy_program_is_not_ended_by_the_looks(self):
        busy = self.file("busy.py", """import contextlib, io, json, logging, time
log = logging.getLogger("x"); log.addHandler(logging.StreamHandler(io.StringIO())); log.propagate = False
@contextlib.contextmanager
def deep(n):
    if n:
        with deep(n - 1): yield
    else: yield
def down(n): return n and down(n - 1)
end = time.time() + 3
while time.time() < end:
    with deep(20): log.warning("a %s", 1)
    down(300); json.loads(json.dumps({"a": [1] * 50}))
""")
        four = self.file("four.py", f"import subprocess, sys\nps = [subprocess.Popen([sys.executable, {busy!r}]) for _ in range(4)]\nprint([p.wait() for p in ps])\n")
        r, _ = self.run_it(8, sys.executable, four)
        self.assertEqual((r.stdout.strip(), r.stderr), ("[0, 0, 0, 0]", ""))

    def test_a_native_call_that_keeps_the_interpreter(self):
        r, _ = self.run_it(7, sys.executable, self.file("n.py", "import re\n\nre.match('(a+)+$', 'a' * 60 + 'b')\n"))
        self.assertIn("on n.py:3 in the last", r.stderr)

    def test_a_child_that_ended_before_the_limit_is_not_told(self):
        r, _ = self.run_it(5, sys.executable, self.file("e.py", "import subprocess, sys, time\nsubprocess.run([sys.executable, '-c', 'import time; time.sleep(1.5)'])\ntime.sleep(60)\n"))
        self.assertEqual(r.stderr.count("\npid "), 1)
        self.assertIn("e.py:3 in <module>", r.stderr)

    def test_the_program_can_use_the_timer_itself(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "4", sys.executable, self.file("t.py", "import faulthandler, time\nfaulthandler.dump_traceback_later(1)\n\ntime.sleep(60)\n")], capture_output=True, text=True, timeout=60)
        self.assertIn("Timeout (0:00:01)!", r.stderr)  # its own
        self.assertIn("on t.py:4 in the last", r.stderr)

    @unittest.skipUnless(hasattr(os, "fork"), "no fork here")
    def test_no_warning_about_threads_at_a_fork(self):
        r, _ = self.run_it(30, sys.executable, "-W", "always", self.file("w.py", "import os\nfor i in range(30):\n    p = os.fork()\n    if p == 0: os._exit(0)\n    os.waitpid(p, 0)\n"))
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_a_sitecustomize_of_the_user_still_runs(self):
        self.file("mine/sitecustomize.py", "print('mine')\n")
        r, _ = self.run_it(30, sys.executable, "-c", "import sitecustomize; print(sitecustomize.__file__)", env={**os.environ, "PYTHONPATH": str(self.dir / "mine")})
        self.assertEqual(r.stdout.split("\n")[0], "mine")
        self.assertIn(os.path.join("mine", "sitecustomize.py"), r.stdout)

    def test_says_when_it_cannot_look(self):
        r, _ = self.run_it(1, sys.executable, "-I", self.file("d.py", DEADLOCK))
        self.assertEqual(r.returncode, 124)
        self.assertIn("no Python of it could be looked at", r.stderr)

    def test_bad_calls(self):
        for cmd in ((), ("0", "python"), ("-1", "python"), ("nan", "python"), ("inf", "python"), ("ten", "python"), ("5",)):
            r = subprocess.run([sys.executable, str(SCRIPT), *cmd], capture_output=True, text=True, timeout=30)
            self.assertEqual(r.returncode, 2, cmd)
            self.assertIn("SECONDS COMMAND", r.stdout + r.stderr)
        self.assertEqual(self.run_it(5, "no-such-program-here")[0].returncode, 127)

    def test_workers_that_stand_alike_are_told_once(self):
        look = 'Timeout (0:00:01)!\nThread 0x1 (most recent call first):\n  File "{}", line 3 in f\n'
        for pid, file, began in ((11, "w.py", 2), (12, "w.py", 3), (13, "main.py", 1)):
            self.file(f"{pid}.txt", json.dumps([began, f"run {pid}", "/lib"]) + "\n" + look.format(file) * 4)
        out = io.StringIO()
        stuck.report(self.dir, out)
        heads = [x for x in out.getvalue().splitlines() if x.startswith("pid")]
        self.assertEqual(heads[0], "pid 13: run 13")
        self.assertEqual(sorted(heads[1][4:10].split(", ")) + [heads[1][10:]], ["11", "12", ": run 11"])

    def test_a_last_look_cut_short_is_left_out(self):
        full = 'Timeout (0:00:01)!\nThread 0x1 [w] (most recent call first):\n  File "a.py", line 3 in f\n'
        _, got = stuck.looks("[]\n" + full * 3 + "Timeout (0:00:01)!\nThread 0x1 [w] (most rec")
        self.assertEqual(got, [{("1", "w"): [("a.py", "3", "f")]}] * 3)


if __name__ == "__main__":
    unittest.main()
