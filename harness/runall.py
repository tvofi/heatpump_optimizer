"""Every case of a harness folder on the trees main, base, fix; one JSON row file per run. runall.py <harness> <out> <house script> <cases module>"""
import os, subprocess, sys, importlib
from concurrent.futures import ThreadPoolExecutor
h, out, script, mod = sys.argv[1:5]; S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, h); C = importlib.import_module(mod).CASES
def run(a):
    t, c = a; f = f"{out}/{t}.{c}.txt"
    if os.path.exists(f) and "RESULT" in open(f).read(): return
    r = subprocess.run([sys.executable, f"{h}/{script}", c], cwd=f"{S}/t{t}", capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "tests/hastub:custom_components:tests"})
    open(f, "w").write(r.stdout + ("" if r.returncode == 0 else "ERR " + r.stderr[-1500:])); print(t, c, r.returncode, flush=True)
with ThreadPoolExecutor(4) as x: list(x.map(run, [(t, c) for c in C for t in ("main", "base", "fix")]))
print("ALL DONE", len(C))
