#!/usr/bin/env python3
"""Runs one harness command, echoes its output, adds `RESULT v=<value> unit` for one printed value."""
import re, subprocess, sys
name, cmd = sys.argv[1], sys.argv[2:]
p = subprocess.run(cmd, capture_output=True, text=True)
sys.stdout.write(p.stdout)
sys.stderr.write(p.stderr)
r = dict(re.findall(r"^RESULT (\S+?)=(\S+)", p.stdout, re.M))
if name in r:
    print(f"RESULT v={r[name]} value")
sys.exit(p.returncode)
