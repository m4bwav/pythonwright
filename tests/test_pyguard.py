import os
import subprocess
import sys
import tempfile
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

    def test_an_encoding_variable_does_not_reach_isolated_python(self):
        for cmd in ('cd x && PYTHONIOENCODING=utf-8 python -I -c "print(1)"', "export PYTHONUTF8=1; python -I x.py",
                    "PYTHONUTF8=1 py -3 -I x.py", "$env:PYTHONUTF8=1; python -W ignore -I x.py", "PYTHONUTF8=1 python -BI x.py"):
            self.assertIn("-X utf8", (g.pre_verdict(cmd, win=True, stub=False) or ["", ""])[1], cmd)
            self.assertIsNone(g.pre_verdict(cmd, win=False, stub=False), cmd)
        for cmd in ("PYTHONUTF8=1 python x.py", "PYTHONUTF8=1 python -I -X utf8 x.py", "python -I x.py", "PYTHONUTF8=1 python x.py -I",
                    "PYTHONUTF8=1 python x.py; grep -I a b", "echo 'PYTHONUTF8=1 python -I x.py'"):
            self.assertIsNone(g.pre_verdict(cmd, win=True, stub=False), cmd)

    def test_no_program_and_nothing_to_read(self):
        for cmd in ("python", "python -", "python - < /dev/null", "python </dev/null", "python -u - < /dev/null > out.txt 2>&1", "python - > out.txt 2>&1 < /dev/null",
                    "cd x && python - < /dev/null &", "FOO=1 py -3 - < /dev/null", "python -X utf8 - < /dev/null", "python -i x.py < /dev/null", "python - < NUL",
                    "python - a b < /dev/null", "python - <<'EOF' < /dev/null\nprint(1)\nEOF", "timeout 5 python -", "timeout -k 1 5 python - </dev/null", "x=$(python - </dev/null)",
                    "python -\\\n < /dev/null", "ls < /dev/null; python -", "ls || python",
                    "if true; then python -; fi", "for i in 1 2; do python - < /dev/null; done", "env -u PYTHONUTF8 A=1 python -", "python3.14 - < /dev/null", "a=(1 2)\npython",
                    "case $x in a) ls;; esac\npython"):
            self.assertEqual("deny", (g.pre_verdict(cmd, win=True, stub=False) or [""])[0], cmd)
            self.assertIsNone(g.pre_verdict(cmd, win=False, stub=False), cmd)
        for cmd in ("python x.py < /dev/null", "python -m pytest -q < /dev/null", "python -c 'print(1)' < /dev/null", "python -u x.py a < /dev/null", "python -W ignore x.py < /dev/null",
                    "python - <<'EOF'\nprint(1)\nEOF", "python - < /dev/null <<'EOF'\nprint(1)\nEOF", "PYTHON_BASIC_REPL=1 python - < /dev/null", "cat x | python -", "cat x | (cd y && python -)",
                    "python - <<< 'print(1)'", 'PY="C:/x/python.exe"; "$PY" x.py', "python-config", "python.org", "PYTHONPATH=. pytest", "(cd y && python -) < x.py", "ssh host python -", "wsl python3 - < /dev/null", "python - < x.py", "while read a; do python -; done < list", "python --version", "python -VV", "python -?", "py -0p", "py --list", "py -3.12 x.py",
                    "which python", "echo 'python - < /dev/null'", "python x.py > /dev/null", "python -Bc 'x' </dev/null", "cat <<'E' > n.md\npython - < /dev/null\nE\n"):
            self.assertIsNone(g.pre_verdict(cmd, win=True, stub=False), cmd)

    def test_a_list_or_a_here_string_that_names_python_is_no_call(self):
        for cmd in ("tools=(\n  git\n  python\n  node\n)", "$tools = @(\n  git\n  python\n)", "case $x in\n  python) echo 1;;\nesac",
                    "git commit -m @'\nit's about\npython - < /dev/null\n'@"):
            self.assertIsNone(g.pre_verdict(cmd, win=True, stub=False), cmd)

    def test_no_command_line_holds_the_guard_up(self):
        for part in ("timeout ", "env ", "case x in\npython\n", "a=(\npython\n", "a=(b)\npython x\n", "python -u ", "> a "):
            code = "import sys; sys.path.insert(0, %r); import pyguard as g; g.pre_verdict(%r * 5000, win=True, stub=False)" % (os.path.dirname(g.__file__), part)
            subprocess.run([sys.executable, "-c", code], stdin=subprocess.DEVNULL, timeout=20, check=True)

    @unittest.skipUnless(os.name == "nt" and (3, 13) <= sys.version_info < (3, 14, 11), "only these versions, only on Windows")
    def test_the_prompt_on_the_null_device_never_ends(self):
        with tempfile.TemporaryFile() as out:                                          # repaired in 3.14.11: the guard can go when no such Python is left
            p = subprocess.Popen([sys.executable, "-"], stdin=subprocess.DEVNULL, stdout=out, stderr=out)
            try:
                with self.assertRaises(subprocess.TimeoutExpired):
                    p.wait(timeout=3)
            finally:
                p.kill()
                p.wait()
            self.assertGreater(out.seek(0, 2), 100000)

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
