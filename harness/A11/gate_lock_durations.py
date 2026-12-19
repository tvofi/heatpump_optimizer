#!/usr/bin/env python3
"""D5 A11: the recorded durations tests/gate_lock.py's SLOT_MIN_SECONDS comment quotes.

Count key: each "<script> (<n> s)" figure in the comment block directly above
``SLOT_MIN_SECONDS = `` whose n differs by more than 10 % from what
``gate_lock._recorded_seconds(<script>)`` returns (the value needs_lease and
wait_bound_for read from tests/closures.json's ``recorded`` table).
Null control: the module docstring's "69 s SLOT_MIN_SECONDS" and
"1800 s LEASE_SECONDS" against the evaluated constants.

    PYTHONPATH=tests/hastub python3 gate_lock_durations.py --root .
"""
import argparse, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
root = os.path.abspath(ap.parse_args().root)
os.chdir(root)
sys.path.insert(0, os.path.join(root, "tests"))
import gate_lock as gl  # noqa: E402

lines = open("tests/gate_lock.py").read().splitlines()
i = next(k for k, l in enumerate(lines) if l.startswith("SLOT_MIN_SECONDS ="))
block = []
k = i - 1
while k >= 0 and lines[k].lstrip().startswith("#"):
    block.insert(0, lines[k]); k -= 1
text = " ".join(l.lstrip("# ").strip() for l in block)
stale = 0
for script, n in re.findall(r"([\w]+\.py) \((\d+(?:\.\d+)?) s\)", text):
    rec = gl._recorded_seconds(f"tests/{script}")
    bad = rec is None or abs(float(n) - rec) > 0.10 * rec
    stale += bad
    print(f"  {script}: comment {n} s, _recorded_seconds {rec} -> {'STALE' if bad else 'ok'}")
print(f"RESULT stale_durations={stale}")
doc = gl.__doc__
nc = int(not (f"{gl.SLOT_MIN_SECONDS} s ``SLOT_MIN_SECONDS``" in doc
              and f"{gl.LEASE_SECONDS} s ``LEASE_SECONDS``" in doc))
print(f"RESULT null_control_constants_mismatch={nc}")
