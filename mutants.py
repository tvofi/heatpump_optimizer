"""Each planted change to one_date.py must fail --self-test. Run from a clone's root: mutants.py <folder of one_date.py>."""
import subprocess, sys, tempfile, os
from concurrent.futures import ThreadPoolExecutor
S = open(os.path.join(sys.argv[1], "one_date.py")).read()
M = {"tie passes": ("if fall(p) <= 0: out", "if fall(p) < 0: out"), "moves raise the rate": ('p["open"] - p["moved"]     #', 'p["open"]     #'),
     "any carry refuses": ('"carries72": len(now["strand"] - then["strand"])', '"carries72": len(now["strand"])'), "no carry refuses": ("if carry and p[carry]", "if False"),
     "stale bound": ('if p["age_h"] > STALE: out', 'if p["age_h"] >= STALE: out'), "check never ends": ("> WIN * 3600 else None", "> 1e12 else None"),
     "moved is finished": ('moved = out - now["fin"]', "moved = set()"), "one end only": ('p["t"] + SPAN * likely(p) * 3600)', ")"), "reads one state": ("on(at - WIN * 3600)", "on(at)"),
     "clock time always": ("if t - now > 86400 else", "if False else")}
def run(kv):
    a, b = kv[1]
    assert S.count(a) == 1, (kv[0], S.count(a))
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "one_date.py"); open(f, "w").write(S.replace(a, b))
        return kv[0], subprocess.run([sys.executable, f, "--self-test"], capture_output=True).returncode
with ThreadPoolExecutor(4) as e:
    r = list(e.map(run, M.items()))
for k, c in r: print("killed" if c else "SURVIVED", k)
sys.exit(any(not c for _, c in r))
