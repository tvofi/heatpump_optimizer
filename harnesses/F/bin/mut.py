#!/usr/bin/env python3
# mut.py FILE OLD NEW -- apply one textual mutation, run FILE --self-test, restore. Prints FAIL lines and summary.
import sys, subprocess, shutil
p, a, b = sys.argv[1:4]
s = open(p).read()
if a not in s:
    print("NOAPPLY", p, repr(a)); sys.exit(3)
open(p, "w").write(s.replace(a, b, 1))
try:
    cmd = sys.argv[4:] or ["bash", p, "--self-test"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    out = (r.stdout + r.stderr).splitlines()
    fails = [l for l in out if "FAIL" in l]
    tail = [l for l in out if "passed" in l][-1:]
    print(f"== {p} [{a!r} -> {b!r}] rc={r.returncode} fails={len(fails)}", *fails[:2], *tail, sep="\n   ")
finally:
    open(p, "w").write(s)
