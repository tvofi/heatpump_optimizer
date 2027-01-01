"""Wrapper: run a harness unchanged, print one of its RESULT values under the metric's name.
usage: pick.py HARNESS SOURCE_RESULT METRIC"""
import os, re, subprocess, sys
h, src, dst = sys.argv[1:]
env = dict(os.environ, PYTHONPATH="tests/hastub")
p = subprocess.run([sys.executable, h], env=env, capture_output=True, text=True)
sys.stderr.write(p.stderr)
for line in p.stdout.splitlines():
    m = re.match(r"RESULT (\w+)=(.*)", line)
    if not m:
        continue
    if m[1] == src:
        print(f"RESULT {dst}={m[2]}")
    if m[1] in ("thread_factor", "load1", "swapins"):
        print(line)
sys.exit(p.returncode)
