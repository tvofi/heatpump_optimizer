#!/usr/bin/env python3
"""Run a command and reprint one of its RESULT lines under another name."""
import re, subprocess, sys
src, dst, cmd = sys.argv[1], sys.argv[2], sys.argv[3]
p = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
sys.stderr.write(p.stderr)
for line in p.stdout.splitlines():
    m = re.match(r"RESULT (\w+)=(.*)$", line)
    if m and m.group(1) == src:
        print(f"RESULT {dst}={m.group(2)}")
    elif m and m.group(1) in ("load1", "thread_factor", "swapins"):
        print(line)
sys.exit(p.returncode)
