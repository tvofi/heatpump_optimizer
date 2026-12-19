#!/usr/bin/env bash
# c4 D5 C1 harness, tests/cycle_lane.py: the comment above RETAIN_FLOOR_B says "The floor is 2x
# the larger of those" (the largest clean reading it names, "up to <N>"). Compares
# RETAIN_FLOOR_B with 2 x N. Key: 1 when RETAIN_FLOOR_B != 2 * N.
set -euo pipefail
ROOT=${1:?root}; cd "$ROOT"
python3 -I - <<'PY'
import re
s = open("tests/cycle_lane.py", encoding="utf-8").read()
floor = int(re.search(r"^RETAIN_FLOOR_B = (\d+)", s, re.M).group(1))
block = s[:s.index("RETAIN_FLOOR_B =")].rsplit("\n\n", 1)[-1]
block = " ".join(l.strip().lstrip("#").strip() for l in block.splitlines())
n = max(int(x) for x in re.findall(r"(?:up to |-)(\d{3,})", block))
says = re.search(r"The floor is (\d)x the larger", block)
k = int(says.group(1)) if says else None
print(f"RETAIN_FLOOR_B={floor} stated={k}x{n}={k*n if k else None} ratio={floor/n:.3f}")
print(f"RESULT contradicted={int(bool(k) and floor != k*n)}")
PY
