import os
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "skills" / "pythonwright" / "scripts" / "run_limited.py"
sys.path.insert(0, str(SCRIPT.parent))
from run_limited import run_limited  # noqa: E402

BEAT = """import os, sys, time
print("started", flush=True)
if "alone" in sys.argv: os.setsid()
end = time.time() + 40
while time.time() < end and not os.path.exists(sys.argv[1] + ".stop"):
    with open(sys.argv[1], "a") as f: f.write(".")
    time.sleep(0.1)
"""
START = "import subprocess, sys; subprocess.{how}([sys.executable, *sys.argv[1:]]); {then}"


class Limited(unittest.TestCase):
    """The program under test adds a dot to a file ten times a second: it runs as long as the file grows."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = pathlib.Path(d.name)
        self.dots, self.beat = self.dir / "dots", self.dir / "beat.py"
        self.beat.write_text(BEAT, encoding="utf-8")
        self.addCleanup(self.stop)

    def stop(self):
        (self.dir / "dots.stop").touch()
        while self.runs():
            pass

    def runs(self):
        size = lambda: self.dots.stat().st_size if self.dots.exists() else 0
        was = size()
        time.sleep(0.6)
        return size() > was

    def limit(self, cmd, **kw):
        """Seconds until the call was back, and the TimeoutExpired it raised."""
        t = time.time()
        with self.assertRaises(subprocess.TimeoutExpired) as got:
            run_limited(cmd, 2, **kw)
        return time.time() - t, got.exception

    def test_ends_the_whole_tree_at_the_limit(self):
        py, beat = sys.executable, [str(self.beat), str(self.dots)]
        line = subprocess.list2cmdline([py, *beat])
        child = [py, "-c", START.format(how="run", then="")] + beat
        gone = [py, "-c", START.format(how="Popen", then="")] + beat  # starts it and ends, and leaves it the pipe
        for label, cmd, kw in (("shell", line, {"shell": True}), ("shell, two commands", f'"{py}" -V && {line}', {"shell": True}), ("its child", child, {}), ("an orphan", gone, {})):
            for pipe in (True, False):
                if label == "an orphan" and not pipe:
                    continue  # nothing holds the call: that one is back in time
                with self.subTest(label, pipe=pipe):
                    self.dots.unlink(missing_ok=True)
                    took, e = self.limit(cmd, **kw, **({"capture_output": True, "text": True} if pipe else {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}))
                    self.assertLess(took, 6)
                    self.assertTrue(self.dots.exists())
                    self.assertFalse(self.runs())
                    if pipe:
                        self.assertIn("started", e.output)

    def test_answers_like_subprocess_run(self):
        say = "import sys; print(sys.stdin.read().upper()); print('err', file=sys.stderr); sys.exit(3)"
        for kw in ({"text": True, "input": "a\nb"}, {"input": b"a\nb"}):
            ours, theirs = (f([sys.executable, "-c", say], timeout=30, capture_output=True, **kw) for f in (run_limited, subprocess.run))
            self.assertEqual((ours.args, ours.returncode, ours.stdout, ours.stderr), (theirs.args, 3, theirs.stdout, theirs.stderr))
        with self.assertRaises(subprocess.CalledProcessError) as got:
            run_limited([sys.executable, "-c", say], 30, check=True, capture_output=True, input=b"")
        self.assertEqual((got.exception.returncode, got.exception.stderr.strip()), (3, b"err"))
        with self.assertRaises(FileNotFoundError):
            run_limited(["no-such-program-here"], 5)
        for kw in ({"input": b"a", "stdin": subprocess.DEVNULL}, {"capture_output": True, "stderr": subprocess.STDOUT}):
            for f in (run_limited, subprocess.run):
                with self.subTest(kw, f=f.__name__), self.assertRaises(ValueError):
                    f([sys.executable, "-V"], timeout=30, **kw)

    def test_what_a_command_leaves_running_in_time_goes_on(self):
        r = run_limited([sys.executable, "-c", START.format(how="Popen", then="import time; time.sleep(1)"), str(self.beat), str(self.dots)], 30, stdout=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0)
        self.assertTrue(self.runs())

    @unittest.skipUnless(os.name == "nt", "a job object is a thing of Windows")
    def test_ends_with_the_script_on_windows(self):
        code = f"import sys; sys.path.insert(0, {str(SCRIPT.parent)!r}); from run_limited import run_limited; run_limited([sys.executable, {str(self.beat)!r}, {str(self.dots)!r}], 60)"
        p = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.DEVNULL)
        end = time.time() + 20
        while not self.dots.exists() and time.time() < end:
            time.sleep(0.1)
        self.assertTrue(self.runs())
        p.kill()
        p.wait()
        self.assertFalse(self.runs())

    @unittest.skipIf(os.name == "nt", "nothing leaves the job on Windows")
    def test_a_program_that_left_the_tree_cannot_hold_the_call(self):
        took, e = self.limit([sys.executable, "-c", START.format(how="Popen", then=""), str(self.beat), str(self.dots), "alone"], capture_output=True)
        self.assertLess(took, 12)


if __name__ == "__main__":
    unittest.main()
