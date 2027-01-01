#!/usr/bin/env python3
"""Runs vat_kind.py and prints its control ratios as one RESULT."""
import re, subprocess, sys
p = subprocess.run([sys.executable, "dev/audit/rounds/round13/D4/s2/vat_kind.py"], capture_output=True, text=True)
sys.stdout.write(p.stdout)
v = [float(x) for x in re.findall(r"control factor=\S+ stored=\S+ ratio=([0-9.]+)", p.stdout)]
print(f"RESULT null_control_ratio={min(v)}..{max(v)} cells={len(v)}" if v else "RESULT null_control_ratio=none")
sys.exit(p.returncode)
