"""Evaluate every unit check of checks/*.jsonl against the tree at D5_ROOT.
Usage: PYTHONPATH=tests/hastub python3 run_checks.py [shard ...]   (from the export root)
RESULT <shard> rows/held/failed/error, one line per shard; results/<shard>.jsonl per unit."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import json, pathlib, sys, warnings
warnings.filterwarnings("ignore", category=SyntaxWarning)
from concurrent.futures import ProcessPoolExecutor
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))

def run(p):
    import ns
    out, n = [], {"held": 0, "failed": 0, "error": 0}
    for l in p.read_text().splitlines():
        if not l.strip(): continue
        try: r = json.loads(l)
        except ValueError as e: n["error"] += 1; out.append({"unit": "?", "state": "error", "msg": f"json {e}"}); continue
        if not r.get("check"): continue
        env = {k: v for k, v in vars(ns).items() if not k.startswith("_")}
        try: s, msg = ("held" if eval(r["check"], env) else "failed"), ""
        except Exception as e: s, msg = "error", f"{type(e).__name__}: {e}"[:200]
        n[s] += 1; out.append({"unit": r["unit"], "state": s, "msg": msg})
    d = pathlib.Path(os.environ.get("D5_OUT", H / "results")); d.mkdir(parents=True, exist_ok=True)
    (d / p.name).write_text("".join(json.dumps(o) + "\n" for o in out))
    return p.stem, n

if __name__ == "__main__":
    ps = sorted((H / "checks").glob("*.jsonl"))
    if sys.argv[1:]: ps = [p for p in ps if p.stem in sys.argv[1:]]
    with ProcessPoolExecutor(4) as ex:
        for s, n in ex.map(run, ps): print("RESULT", s, *(f"{k}={v}" for k, v in n.items()), flush=True)
