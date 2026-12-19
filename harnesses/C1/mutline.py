#!/usr/bin/env python3
"""mutline.py FILE LINE OLD NEW -- CMD : replace OLD by NEW on line LINE only (1-based), run CMD in the tree copy, revert."""
import subprocess, sys, os
T = "/tmp/claude-0/-home-user-heatpump-optimizer/82fad478-1fe8-55ca-a001-7563f177656e/scratchpad/out/C1/tree"
f, ln, old, new = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
cmd = sys.argv[sys.argv.index("--")+1:]
p = os.path.join(T, f); L = open(p).read().split("\n")
if old not in L[ln-1]: print(f"MUTANT NOT APPLIED line {ln}: {L[ln-1][:100]!r}"); sys.exit(3)
L[ln-1] = L[ln-1].replace(old, new, 1); open(p, "w").write("\n".join(L))
try:
    import tempfile; env = dict(os.environ, PYTHONPATH="tests/hastub", HPO_PLANDATA=T+"/../pd", PYTHONPYCACHEPREFIX=tempfile.mkdtemp(prefix="pyc-", dir=T+"/.."))
    r = subprocess.run(cmd, cwd=T, capture_output=True, text=True, timeout=int(os.environ.get("TO","400")), env=env)
    out = (r.stdout + r.stderr).strip().splitlines()
    print(f"MUTANT {f}:{ln} {old!r}->{new!r}; rc={r.returncode}")
    for l in out[-int(os.environ.get("TAIL","1")):]: print("  |", l[:220])
except subprocess.TimeoutExpired: print(f"MUTANT {f}:{ln} TIMEOUT")
finally: subprocess.run(["git", "checkout", "--", f], cwd=T)
