import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hooks"))
import pyguard as g  # noqa: E402



class Pre(unittest.TestCase):
    def test_python3_stub(self):
        self.assertEqual(g.pre_verdict("python3 x.py", win=True, stub=True)[0], "deny")
        self.assertIsNone(g.pre_verdict("python3 x.py || python x.py", win=True, stub=True))
        self.assertIsNone(g.pre_verdict("python3 x.py", win=False, stub=True))
        self.assertIsNone(g.pre_verdict("python x.py", win=True, stub=True))

    def test_grader_cases(self):
        for cmd in ('py -3 x.py || python3 x.py', 'git commit -m "fix; python3 now denied"',
                    'echo "use && python3 x"', 'git commit -m "msg\npython3 removed"'):
            self.assertIsNone(g.pre_verdict(cmd, win=True, stub=True), cmd)
        self.assertEqual("warn", g.pre_verdict("python -c \"open('/tmp')\"", win=True, stub=False)[0])
        self.assertEqual("warn", g.pre_verdict("python -c \"open('/c/foo/x')\"", win=True, stub=False)[0])

    def test_remote_python_ignored(self):
        self.assertIsNone(g.pre_verdict("wsl.exe -d Ubuntu -- sh -lc 'python3 x.py'", win=True, stub=True))

    def test_msys_paths_in_code(self):
        self.assertEqual("warn", g.pre_verdict("python -c \"open('/tmp/x')\"", win=True, stub=False)[0])
        self.assertEqual("warn", g.pre_verdict("python - <<'EOF'\nopen(\"/c/Users/a\")\nEOF", win=True, stub=False)[0])
        self.assertIsNone(g.pre_verdict("python x.py /tmp/out", win=True, stub=False))

    def test_not_python(self):
        self.assertIsNone(g.pre_verdict("ls /tmp", win=True, stub=True))


class Post(unittest.TestCase):
    def test_cp1252(self):
        out = "UnicodeEncodeError: 'charmap' codec can't encode character"
        self.assertIn("PYTHONUTF8", g.post_hint(out))
        self.assertIsNone(g.post_hint('  "prompt": "My script crashes with ' + out + '"'))  # a file about it was read

    def test_clean(self):
        self.assertIsNone(g.post_hint("all good"))

    def test_module_found(self):
        self.assertIn("importable", g.post_hint("ModuleNotFoundError: No module named 'json'"))


class Edit(unittest.TestCase):
    def test_syntax(self):
        import tempfile
        d = tempfile.mkdtemp()
        p = os.path.join(d, "a.py")
        with open(p, "w") as f:
            f.write("def x(:\n")
        self.assertTrue(g.edit_problem(p))
        with open(p, "w") as f:
            f.write("x = 1\n")
        self.assertIsNone(g.edit_problem(p))


if __name__ == "__main__":
    unittest.main()


class FailureLog(unittest.TestCase):
    def test_logs_tracebacks_only(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            tb = "Traceback (most recent call last):\n  File \"x.py\", line 1\nKeyError: 'name'"
            path = g.log_failure(tb, "python x.py", None, home=d)
            self.assertIsNone(g.log_failure("Exit code 1", "python y.py", None, home=d))
            with open(path, encoding="utf-8") as fh:
                rows = [json.loads(x) for x in fh]
            self.assertEqual([(r["exc"], r["hinted"]) for r in rows], [("KeyError", False)])
