#!/bin/bash
# verify-D14-2 (own harness): runs every finding's seam_rule as written. Metric: lines it prints. Run from the audit tree: v_seams.sh
python3 - <<'P'
import json, os, subprocess
for x in json.load(open(os.path.expanduser("~/FINDINGS.json"))):
    r = x["seam_rule"]
    if "cycle_calls" in r or "class_ratchet.py" in r: print("##", x["id"], "program:", r); continue
    o = subprocess.run(r, shell=True, capture_output=True, text=True); L = o.stdout.splitlines()
    print("##", x["id"], "rc", o.returncode, "lines", len(L), o.stderr.strip()[:120]); [print("   ", l[:170]) for l in L[:16]]
P
