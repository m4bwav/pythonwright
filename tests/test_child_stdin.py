import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "pythonwright" / "scripts" / "child_stdin.py"
sys.path.insert(0, str(SCRIPT.parent))
from child_stdin import silent_calls  # noqa: E402

SILENT = """import asyncio
import subprocess
import subprocess as sp
from subprocess import check_output as co
from run_limited import run_limited

subprocess.run(["ffmpeg", "-i", "a.wav"])
def cut(cmd):
    return sp.Popen(cmd, stdout=sp.PIPE)
co(["ssh", "host"])
run_limited(["ffmpeg"], 5)
async def go():
    await asyncio.create_subprocess_exec("ffmpeg")
"""
NAMED = """import subprocess
import app

subprocess.run(["ffmpeg"], stdin=subprocess.DEVNULL)
subprocess.run(["cat"], input="text", text=True)
subprocess.Popen(["vim"], stdin=None)
def run(cmd, **kw):
    return subprocess.run(cmd, **kw)
app.run(["ffmpeg"])
run(["ffmpeg"])
"""
# reads its list two bytes at a time, like the `read` of a shell, and starts a program that reads its own standard input
LOOP = """import os, subprocess, sys
n = 0
while os.read(0, 2):
    n += 1
    subprocess.run([sys.executable, "-c", "import sys; sys.stdin.read()"]{how})
print(n)
"""


class ChildStdin(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = pathlib.Path(d.name)

    def run_script(self, *args):
        r = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8",
                           stdin=subprocess.DEVNULL)
        return r.returncode, r.stdout, r.stderr

    def test_calls_that_say_nothing(self):
        self.assertEqual([(n, f) for n, f, _ in sorted(silent_calls(SILENT))], [(7, ""), (9, "cut"), (10, ""), (11, ""), (13, "go")])
        self.assertIn((7, "", '["ffmpeg", "-i", "a.wav"]'), list(silent_calls(SILENT)))

    def test_calls_that_name_it_and_other_objects(self):
        self.assertEqual(list(silent_calls(NAMED)), [])

    def test_folder_exit_code_and_only(self):
        (self.dir / "a.py").write_text(SILENT, encoding="utf-8")
        (self.dir / "b.py").write_text(NAMED, encoding="utf-8")
        (self.dir / "c.py").write_text("\ufeffimport subprocess\nsubprocess.run(['git'])\n", encoding="utf-8")
        (self.dir / ".venv").mkdir()
        (self.dir / ".venv" / "d.py").write_text(SILENT, encoding="utf-8")
        code, out, _ = self.run_script(self.dir)
        d = json.loads(out)
        self.assertEqual((code, d["ok"], d["files"], len(d["calls"])), (1, False, 3, 6))
        d = json.loads(self.run_script(self.dir, "--only", "ffmpeg,ssh")[1])
        self.assertEqual((d["files"], len(d["calls"])), (2, 5))
        code, out, _ = self.run_script(self.dir / "b.py")
        self.assertEqual((code, json.loads(out)["ok"]), (0, True))

    def test_a_file_that_does_not_parse_is_no_pass(self):
        (self.dir / "a.py").write_text("print 'old'\n", encoding="utf-8")
        code, out, _ = self.run_script(self.dir)
        self.assertEqual((code, len(json.loads(out)["unread"])), (1, 1))

    def test_a_missing_path_is_an_error(self):
        code, _, err = self.run_script(self.dir / "nothing.py")
        self.assertEqual(code, 2)
        self.assertIn("not found", err)

    def test_the_fault_and_the_cure(self):
        """A list of three: the program eats the rest of it, unless the call gives it nothing to read."""
        for how, rounds in (("", 1), (", stdin=subprocess.DEVNULL", 3)):
            r = subprocess.run([sys.executable, "-c", LOOP.format(how=how)], input=b"a\nb\nc\n", capture_output=True, timeout=60)
            self.assertEqual((r.returncode, int(r.stdout)), (0, rounds), r.stderr)

    def test_this_repository_keeps_the_rule(self):
        code, out, err = self.run_script(ROOT / "skills", ROOT / "hooks", ROOT / "scripts")
        self.assertEqual(code, 0, out + err)


if __name__ == "__main__":
    unittest.main()
