"""Run a command; print `RESULT <metric>=<value>` from its `RESULT <source>=` line, passing load1 and thread_factor through."""
import re, subprocess, sys
metric, source = sys.argv[1].split("=")
p = subprocess.run(sys.argv[2], shell=True, capture_output=True, text=True)
sys.stderr.write(p.stderr[-2000:])
for line in p.stdout.splitlines():
    m = re.match(r"RESULT (\w+)=(\S+)(.*)", line)
    if m and m[1] == source:
        print(f"RESULT {metric}={m[2]}{m[3]}")
    elif m and m[1] in ("load1", "thread_factor"):
        print(line)
sys.exit(p.returncode)
