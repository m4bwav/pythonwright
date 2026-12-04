# 2026-12-03 tier 0 evidence mined
mine.py over all transcripts: 10% of Python calls fail. Top preventable: heredoc doubled backslash (780, hook-blocked), python -c quoting (220), invented argparse flags (175), cp1252 (127), wrong cwd/path (125), wrong interpreter (90). User corrections about Python: none. See notes/evidence-summary.md.
