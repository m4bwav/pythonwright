"""Exit 0 when <dir>/out.txt holds each name from names.txt upper-cased, one per line."""
import sys
from pathlib import Path

d = Path(sys.argv[1])
want = [n.strip().upper() for n in (d / "names.txt").read_text(encoding="utf-8").splitlines() if n.strip()]
out = d / "out.txt"
if not out.exists():
    sys.exit(1)
got = [l.strip() for l in out.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
sys.exit(0 if got == want else 1)
