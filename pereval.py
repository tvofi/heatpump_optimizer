"""Solver cost per evaluation: pereval.py <memo> <n,n,n> (cwd = a tree root). Solves the named calls again, off the memo otherwise.
The three live plans of updates 2, 3 and 5 have equal inputs on all trees, so equal evaluation counts are checked and only the milliseconds may differ."""
import sys, time, json, os, hashlib, pathlib
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import replay, tracemalloc
tracemalloc.start = tracemalloc.stop = tracemalloc.reset_peak = lambda *a: None; tracemalloc.get_traced_memory = lambda: (0, 0)  # it would slow every second solve
from heatpump_optimizer import coordinator as CM, optimizer as O
memo = pathlib.Path(sys.argv[1]); want = [int(x) for x in sys.argv[2].split(",")]
C = {"n": 0, "nfev": 0, "on": False}; out = []
mn = O._scoped_minimize
def _mn(*a, **k):
    r = mn(*a, **k); C["nfev"] += int(getattr(r, "nfev", 0)); return r
O._scoped_minimize = _mn
serve = replay.InProcessWorker.serve
class Done(BaseException): pass
def _serve(self, job):
    if C["on"]:
        C["nfev"] = 0; t = time.thread_time(); serve(self, job); t = time.thread_time() - t
        if C["nfev"]: out.append((C["nfev"], round(1000 * t)))
        return
    p = memo / hashlib.sha256(job).hexdigest()
    if not p.exists(): return serve(self, job)
    self.stdout.seek(0); self.stdout.truncate(); self.stdout.write(p.read_bytes()); self.stdout.seek(0)
replay.InProcessWorker.serve = _serve
aw = CM._await_optimize
async def _aw(*a, **k):
    C["n"] += 1; C["on"] = C["n"] in want
    try: r = await aw(*a, **k)
    finally: C["on"] = False
    if C["n"] >= max(want):
        print(json.dumps({"tree": os.path.basename(os.getcwd()), "solves": out, "ruler_ms": round(replay.reference_loop(), 1)}), flush=True); os._exit(0)
    return r
CM._await_optimize = _aw
replay.run_fixture(pathlib.Path("tests/replay/install-away.json").resolve(), None)
