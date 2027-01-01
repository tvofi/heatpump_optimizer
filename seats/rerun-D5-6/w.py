#!/usr/bin/env python3
"""Runs one harness, echoes its output, adds `RESULT v=<value> unit` for one printed value."""
import re, subprocess, sys
mode, name, cmd = sys.argv[1], sys.argv[2], sys.argv[3:]
p = subprocess.run([sys.executable] + cmd, capture_output=True, text=True)
sys.stdout.write(p.stdout)
sys.stderr.write(p.stderr)
r = dict(re.findall(r"^RESULT (\S+?)=(\S+)", p.stdout, re.M))
v = r.get(name)
if v is None and name.startswith("false_units[") and "false_units_total" in r:
    v = "0"  # the harness prints no line for a file with no false unit
if v is not None:
    print(f"RESULT v={v} value")
sys.exit(p.returncode)
