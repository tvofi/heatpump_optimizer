"""Reviewer's mutant driver (rev-4192 round 4): delete topology._FI/_NB/_DA
lower-floor layout entries (whole entries) and run tests/features_surface.py."""
import subprocess, sys, os
wt = sys.argv[1]
P = os.path.join(wt, "custom_components/heatpump_optimizer/topology.py")
src = open(P).read().split("\n")
# entries (1-based start, length) per language block
blocks = {"fi": 475, "nb": 553, "da": 631}
entries = [(0, 2, "valve label"), (2, 1, "shunt label"), (3, 2, "valve description"),
           (5, 2, "shunt note"), (7, 2, "requirement")]
def run(drop, name):
    lines = [l for i, l in enumerate(src, 1) if i not in drop]
    open(P, "w").write("\n".join(lines))
    try:
        r = subprocess.run([sys.executable, "tests/features_surface.py"], cwd=wt,
                           env={**os.environ, "PYTHONPATH": "tests/hastub"},
                           capture_output=True, text=True, timeout=900)
        tail = [l for l in (r.stdout + r.stderr).splitlines() if "FEATURE CHECKS" in l or "FAIL" in l][-4:]
        print(f"{name}: rc={r.returncode} {' | '.join(tail)}", flush=True)
    finally:
        open(P, "w").write("\n".join(src))
alld = set()
for lang, s in blocks.items():
    for off, n, nm in entries:
        alld |= set(range(s + off, s + off + n))
which = sys.argv[2] if len(sys.argv) > 2 else "all"
if which in ("all", "both"):
    run(alld, "ALL 15 entries removed")
if which in ("singles", "both"):
    for lang, s in blocks.items():
        for off, n, nm in entries:
            run(set(range(s + off, s + off + n)), f"{lang} {nm} removed")
