#!/usr/bin/env python3
"""D5 S1 harness (A01): fields the docs place where the rendered flow does not show them.

Runs setup_screens.py (setup-screen rows absent from the rendered config-flow
step; navigation sentences naming the wrong options page) and hidden_rows.py
(options-page rows the rendered page hides with no stated reveal) and sums
them. Key: per doc row / sentence, against the schema production renders.
Run from the repo root:  python3 field_location.py --root .
"""
import argparse, os, re, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__))
env = dict(os.environ, PYTHONPATH="tests/hastub")
total = 0
for s, keys in (("setup_screens.py", ("setup_rows_absent", "nav_misplaced")), ("hidden_rows.py", ("unexplained_hidden_rows",))):
    out = subprocess.run([sys.executable, os.path.join(here, s), "--root", a.root], cwd=a.root, env=env,
                         capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        if not line.startswith("RESULT"):
            print(line)
    for line in out.splitlines():
        if line.startswith("RESULT"):
            print(line)
            m = re.match(r"RESULT (\w+)=(\d+)", line)
            if m and m.group(1) in keys:
                total += int(m.group(2))
print("RESULT misplaced_fields_total=%d" % total)
