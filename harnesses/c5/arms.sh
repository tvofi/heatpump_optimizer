#!/usr/bin/env bash
# finite_boundary.py: the module docstring's stated arm count and the
# "# Arm N" section headers the file carries.
ROOT="${1:-.}"
python3 -I - "$ROOT" <<'PY'
import re, sys, pathlib, collections
t = (pathlib.Path(sys.argv[1]) / "tests/finite_boundary.py").read_text()
words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
m = re.search(r"It has (\w+) arms", t)
stated = words.get(m.group(1), -1) if m else None
heads = [int(n) for n in re.findall(r"^# Arm (\d+) (?:--|\u2014) ", t, re.M)]
c = collections.Counter(heads)
dups = sum(v - 1 for v in c.values() if v > 1)
distinct = len(c)
wrong_count = int(stated is not None and stated != distinct)
print(f"stated={stated} headers={heads} distinct={distinct} duplicate_labels={dups}")
print(f"RESULT arm_label_drift={wrong_count + dups}")
PY
