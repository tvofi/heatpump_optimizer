"""compare_runs.py A B FILE..: is each printed result of a re-run the published one? identical, or how many numbers moved and by how much at most."""
import re, sys
from pathlib import Path
N = re.compile(r"-?\d+\.?\d*(?:e-?\d+)?")
for f in sys.argv[3:]:
    x, y = (Path(d, f).read_text() if Path(d, f).exists() else None for d in sys.argv[1:3])
    if x is None or y is None: print(f"{f:26} missing on {'A' if x is None else 'B'}"); continue
    if x == y: print(f"{f:26} identical"); continue
    a, b = N.findall(x), N.findall(y); same = N.sub("#", x) == N.sub("#", y)
    mv = [abs(float(p) - float(q)) for p, q in zip(a, b) if p != q]
    print(f"{f:26} DIFFERS text-same={same} numbers {len(a)}/{len(b)} moved {len(mv)} largest {max(mv, default=0):.4g}")
