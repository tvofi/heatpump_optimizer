#!/usr/bin/env python3
"""Run a command, pass its output through, and print one RESULT line under a plain name.
usage: pick.py NEWNAME UNIT OLDKEY CMD...  (OLDKEY is the exact text between 'RESULT ' and '=')"""
import re, subprocess, sys
new, unit, old, cmd = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE)
sys.stdout.write(p.stdout)
for line in p.stdout.splitlines():
    m = re.match(r"^RESULT " + re.escape(old) + r"=(\S+)", line)
    if m:
        print(f"RESULT {new}={m.group(1)} {unit}")
sys.exit(p.returncode)
