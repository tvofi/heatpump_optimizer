"""Run one command, pass its output on, and reprint chosen RESULT values under another name."""
import re, subprocess, sys

src, dst = sys.argv[1].split(":")
p = subprocess.run(sys.argv[2], shell=True, capture_output=True, text=True)
sys.stdout.write(p.stdout)
sys.stderr.write(p.stderr[-2000:])
found = re.findall(rf"^RESULT {re.escape(src)}=(\S+)(.*)$", p.stdout, re.M)
if found:
    print(f"RESULT {dst}={found[-1][0]}{found[-1][1]}")
sys.exit(p.returncode if found else 3)
