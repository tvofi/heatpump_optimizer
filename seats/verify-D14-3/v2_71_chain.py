"""The strong chain from early_cutoff._STATES to a torn-down coordinator (run as v2_71_shutdown_sweep.py)."""
import gc, asyncio, types
from pathlib import Path
src = (Path(__file__).parent / "v2_71_shutdown_sweep.py").read_text().split("for case in (")[0]
exec(compile(src, "sweep", "exec"))
from heatpump_optimizer import early_cutoff as E
ref, *_ = asyncio.run(one("auto", 99)); gc.collect(); o = ref()
q = [(v, ()) for v in list(E._STATES.values())]; seen = set(); hit = None
while q and hit is None:
    nq = []
    for x, p in q:
        for r in gc.get_referents(x):
            if r is o: hit = p + (x, o); break
            if id(r) in seen or isinstance(r, (type, types.ModuleType, str, int, float)): continue
            if isinstance(r, dict) and "__builtins__" in r: continue
            seen.add(id(r)); nq.append((r, p + (x,)))
        if hit: break
    q = nq
for a, b in zip(hit, hit[1:]):
    d = getattr(a, "__dict__", None) or (a if isinstance(a, dict) else {})
    print(type(a).__name__, [k for k, v in d.items() if v is b] or [s for s in getattr(type(a), "__slots__", ()) if getattr(a, s, None) is b] or getattr(a, "__qualname__", repr(a)[:150]), "->", type(b).__name__)
del o, hit, q, seen, nq, x, r, p, a, b, d
E._STATES.clear(); gc.collect(); print("RESULT alive_after_clearing_early_cutoff=", int(ref() is not None))
