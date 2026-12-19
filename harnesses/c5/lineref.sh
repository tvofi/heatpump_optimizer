#!/usr/bin/env bash
# finite_boundary.py's I1 pins cite production code as <file>.py:<line>.
# A citation holds when the cited line carries the quoted code (backticked
# text after the citation) or, with no quote, the guard named (isfinite).
ROOT="${1:-.}"
python3 -I - "$ROOT" <<'PY'
import re, sys, pathlib
root = pathlib.Path(sys.argv[1])
pkg = root / "custom_components/heatpump_optimizer"
lines = (root / "tests/finite_boundary.py").read_text().splitlines()
# comment blocks starting with "# D3-s"
blocks, cur = [], None
for i, l in enumerate(lines, 1):
    s = l.strip()
    if s.startswith("# D3-s"):
        cur = [i, s[2:]]; blocks.append(cur)
    elif cur and s.startswith("#"):
        cur[1] += " " + s[1:].strip()
    else:
        cur = None
stale = 0
for start, text in blocks:
    for f, n, code in re.findall(r"\b(\w+\.py):(\d+)(?:,\s*`([^`]+)`)?", text):
        src = (pkg / f).read_text().splitlines()
        n = int(n)
        line = src[n - 1] if 0 < n <= len(src) else ""
        ok = (code in line) if code else ("isfinite" in line)
        stale += not ok
        print(f"finite_boundary.py:{start} cites {f}:{n} -> {'holds' if ok else 'STALE'}: {line.strip()[:70]!r}")
print(f"RESULT stale_line_citations={stale}")
PY
