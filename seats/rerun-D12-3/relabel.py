#!/usr/bin/env python3
"""Run a harness, re-print RESULT <old>... under the metric's own name. Usage: relabel.py OLD NEW -- cmd"""
import re, subprocess, sys
old, new = sys.argv[1], sys.argv[2]
p = subprocess.run(" ".join(sys.argv[4:]), shell=True, capture_output=True, text=True)
sys.stderr.write(p.stderr)
for line in p.stdout.splitlines():
    m = re.match(r"RESULT " + re.escape(old) + r"=(.*)$", line)
    if m:
        print(f"RESULT {new}={m.group(1)}")
sys.exit(p.returncode)
