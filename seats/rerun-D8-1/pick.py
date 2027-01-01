"""Run a harness command unchanged and print `RESULT <name>=<sum of the named RESULT values>`.

usage: pick.py NAME SRC[+SRC...] COMMAND
"""
import re
import subprocess
import sys

name, sources, command = sys.argv[1:4]
p = subprocess.run(command, shell=True, capture_output=True, text=True)
sys.stdout.write(p.stdout)
sys.stderr.write(p.stderr)
values = dict(re.findall(r"RESULT (\w+)=(\S+)", p.stdout))
parts = [values.get(s) for s in sources.split("+")]
if all(parts):
    total = sum(float(v) for v in parts)
    print(f"RESULT {name}={int(total) if total.is_integer() else total}")
sys.exit(p.returncode)
