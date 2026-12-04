# House rules for tool scripts

From 20 of the owner's existing plugin scripts ([survey](../../../ai-docs/notes/house-conventions.md), 2026-12-03). Counts are out of 20. Follow the strong ones; the weak ones are the newer style, so prefer them in new code.

## Strong (15+ of 20)

- Standard library only; other imports are sibling scripts in the same folder (20).
- Module docstring with a one-line summary at the top (20).
- Open files with `encoding="utf-8"` (19).
- `if __name__ == "__main__":` guard (18).
- Output is JSON from `json.dumps` (18).
- argparse (15), with `add_subparsers` for subcommands (13).
- `#!/usr/bin/env python3` shebang (15). It is for macOS and Linux; on Windows run the script with `python` or `py -3`.

## Newer style (prefer in new scripts)

- `main()` returns an int, called as `sys.exit(main())` (13).
- One JSON object per run with an `"ok"` key (6).
- `sys.stdout.reconfigure(encoding="utf-8")` at start (6), so cp1252 consoles cannot crash the output.
- State the minimum version in the docstring, "Python 3.9+" (7).
- pathlib over `os.path` (12 vs 13: mixed, so match the file you edit).

## Tests

- Top-level `tests/` folder, `test_<script>.py`, the script imported after `sys.path.insert`.
- unittest, run with `python -m unittest discover -s tests` (5 of 7). Repos that already use pytest (focuswright, lifewright) keep `python -m pytest -q`.
- Skill-only repos with no code tests use TESTS.md and evals instead.
