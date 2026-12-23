#!/usr/bin/env python3
"""Mutate a copy of the tree's dhw_planner.py and run the D2-03 block of tests/features.py over it.
  M-ua: the three planners read the standby coefficient as max(ua, 1e-6) again (the arms must go red).
  M-clamp: the clamp floors the capacity at a COEFFICIENT, max(capacity, 0.05) (the check the comment says guards it).
Usage: python3 h_mutant.py ROOT  [ua|clamp]"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path
root = Path(sys.argv[1]).resolve(); which = sys.argv[2] if len(sys.argv) > 2 else "clamp"
here = Path(__file__).resolve().parent
(here.parent / "tmp").mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=here.parent / "tmp") as d:
    t = Path(d) / "tree"; shutil.copytree(root, t, symlinks=True)
    f = t / "custom_components/heatpump_optimizer/dhw_planner.py"; s = f.read_text()
    if which == "clamp":
        old = "        temp = float(initial_temp)\n\n        for i in range(len(plan)):\n            cop = max("
        start = s.index("    def _clamp_dhw_to_capacity(")
        i = s.index(old, start)
        s = s[:i] + "        capacity = max(capacity, 0.05)\n" + s[i:]
        print("MUTANT clamp: capacity = max(capacity, 0.05) in _clamp_dhw_to_capacity")
    else:
        old = "    ua, c_dhw, room = store.ua_kw_per_c, store.capacity_kwh_per_c, store.ambient_c\n"
        assert s.count(old) == 1
        s = s.replace(old, old + "    ua = max(ua, 1e-6)\n"); print("MUTANT ua: max(ua, 1e-6) in the planners' shared decay/gain read")
    f.write_text(s)
    subprocess.run([sys.executable, str(here / "h_suite.py"), str(t)], env={**os.environ, "STOP": "65640"})
