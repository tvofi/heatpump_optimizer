"""#4480 residual: a stored 1e12 (below store.ABSURD = 1e15) reaches live state.
Run from the repository root: python3 <this file> [control]. Exit 1 = admitted, 0 = not."""
import os, sys
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"): os.environ[_k] = "1"
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.abspath(_p) for _p in ("tests/hastub", "tests", "custom_components")]
CONTROL = "control" in sys.argv[1:]
sys.argv = sys.argv[:1]
import copy
import finite_boundary as fb
fb._dt_util.DEFAULT_TIME_ZONE = fb.ZoneInfo("Europe/Stockholm"); fb._dt_util.freeze(fb._A4_NOW)
disk = fb._a4_seed(fb._a6_enrich)
walk0 = fb._a4_walk
def walk(o, label, found, seen, depth=0):
    if isinstance(o, float) and 1e11 <= abs(o) < 1e15: found.add(("huge", label))
    walk0(o, label, found, seen, depth)
fb._a4_walk = walk
bad = 0
for store, path in (("slab_state", ("slab_c",)), ("tank_memory", ("buffer", "level_c")), ("energy", ("total_cost",)),
                    ("ledger", ("month_reports", "2025-12", "lines", "spot", "sek")), ("accuracy", ("accuracy", "samples", 0, "actual_temp"))):
    key = fb._disk_store_key(store); doc = copy.deepcopy(disk[key])
    if not CONTROL:
        node = doc
        for step in path[:-1]: node = node[step]
        node[path[-1]] = 1e12
    escapes, found = fb._a4_load(key, doc)
    hits = sorted(l for k, l in found if k == "huge"); bad += bool(hits)
    print("RESULT", store, "/".join(map(str, path)), "escapes", escapes, "admitted_at", hits[:2])
raise SystemExit(bool(bad))
