#!/usr/bin/env python3
"""mut.py FILE OLD NEW -- CMD... : apply one exact replacement in the private tree copy, run CMD, revert.
Prints MUTANT applied/rc/last lines. OLD must occur exactly once (or use --all)."""
import subprocess, sys, os
T = "/tmp/claude-0/-home-user-heatpump-optimizer/82fad478-1fe8-55ca-a001-7563f177656e/scratchpad/out/C1/tree"
a = sys.argv[1:]; allf = False
if a[0] == "--all": allf = True; a = a[1:]
f, old, new = a[0], a[1].encode().decode('unicode_escape'), a[2].encode().decode('unicode_escape')
cmd = a[a.index("--")+1:]
p = os.path.join(T, f); src = open(p).read(); n = src.count(old)
if n == 0 or (n > 1 and not allf):
    print(f"MUTANT NOT APPLIED: {n} occurrences"); sys.exit(3)
open(p, "w").write(src.replace(old, new))
try:
    import tempfile; env = dict(os.environ, PYTHONPATH="tests/hastub", HPO_PLANDATA=T+"/../pd", PYTHONPYCACHEPREFIX=tempfile.mkdtemp(prefix="pyc-", dir=T+"/.."))
    r = subprocess.run(cmd, cwd=T, capture_output=True, text=True, timeout=int(os.environ.get("TO","400")), env=env)
    out = (r.stdout + r.stderr).strip().splitlines()
    print(f"MUTANT applied x{n} in {f}; rc={r.returncode}")
    for l in out[-int(os.environ.get("TAIL","4")):]: print("  |", l[:220])
except subprocess.TimeoutExpired:
    print("MUTANT applied; TIMEOUT")
finally:
    subprocess.run(["git", "checkout", "--", f], cwd=T)
