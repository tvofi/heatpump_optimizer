#!/usr/bin/env python3
"""The golden scenarios that are neither claimed nor may-drift, captured as the fixtures are: which of them move between two trees.

  python3 golden_unclaimed.py OUT.json             from the root of each tree
  python3 golden_unclaimed.py --against BASE HEAD  which payload keys moved, and by how much
"""
import json
import os
import sys

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub"]
import numpy as np  # noqa: E402


def moved(a, b):
    out = []
    for key in sorted(set(a) | set(b)):
        x, y = a.get(key), b.get(key)
        try:
            p, q = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
            gap = float(np.nanmax(np.abs(p - q))) if p.shape == q.shape and p.size else (0.0 if p.shape == q.shape else 9e9)
        except (TypeError, ValueError):
            gap = 0.0 if x == y else 9e9
        if gap > 1e-4:
            out.append((key, round(gap, 4)))
    return out


if sys.argv[1] == "--against":
    old, new = (json.load(open(f)) for f in sys.argv[2:4])
    for name in old:
        got = moved(old[name], new[name])
        print(f"{name}: {'MOVED ' + str(got[:9]) if got else 'the same'}")
    print("RESULT moved", sum(bool(moved(old[n], new[n])) for n in old), "of", len(old))
else:
    import env_drift
    import golden
    text = open("tests/golden/claimed_drift.txt").read().split("\n")
    named = {line.split("#")[0].strip() for line in text if line.strip() and not line.startswith("#")}
    named |= {line.split("may-drift:")[1].split()[0] for line in text if line.startswith("# may-drift:") and len(line.split("may-drift:")[1].split()) > 1}
    named |= set(env_drift.RUNNER_CONDITIONAL_4183) | set(env_drift.RUNNER_CONDITIONAL_4952)
    got = {}
    for name, spec in golden.SCENARIOS.items():
        if len(sys.argv) > 2 and name not in sys.argv[2].split(",") or len(sys.argv) < 3 and name in named:
            continue
        got[name] = json.loads(json.dumps(golden.capture(name, spec), default=str))
        print(name, flush=True)
    json.dump(got, open(sys.argv[1], "w"))
    print("RESULT captured", len(got))
