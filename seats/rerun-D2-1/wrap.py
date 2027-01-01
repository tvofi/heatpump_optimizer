"""Run a harness and print one of its RESULT lines under the metric name asked for."""
import re
import subprocess
import sys

metric, source, cmd = sys.argv[1], sys.argv[2], sys.argv[3]
p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
sys.stderr.write(p.stderr)
for line in p.stdout.splitlines():
    m = re.match(r"RESULT (\w+)=(.*)$", line)
    if m and m.group(1) == source:
        print(f"RESULT {metric}={m.group(2)}")
    elif m and m.group(1) in ("thread_factor", "load1", "swapins"):
        print(line)
sys.exit(p.returncode)
