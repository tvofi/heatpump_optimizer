"""Who holds the coordinator after a finished auto cycle? Helper to v2_71_shutdown_sweep.py (same run line)."""
import sys, io, contextlib, gc, asyncio, types
from pathlib import Path
src = (Path(__file__).parent / "v2_71_shutdown_sweep.py").read_text().split("for case in (")[0]
exec(compile(src, "sweep", "exec"))
for case, k in (("auto", 99), ("auto", 7), ("auto", 6), ("now_fixed_mode", 5)):
    ref, done, wrote = asyncio.run(one(case, k)); gc.collect(); gc.collect()
    o = ref(); g = solve_gate.peek(o) if o is not None else None
    print("==", case, k, "alive", o is not None, "gate.extras at shutdown", wrote, "after", bool(g and g.extras), "unplanned", bool(g and g.unplanned))
    solve_gate._GATES.clear(); g = None; gc.collect()
    seen, layer = {id(o)}, [o]
    for d in range(7):
        nxt = []
        for x in layer:
            for r in gc.get_referrers(x):
                if id(r) in seen or r is layer or r is nxt or isinstance(r, types.FrameType): continue
                seen.add(id(r)); nxt.append(r)
                m = next((n for n, mod in list(sys.modules.items()) if getattr(mod, "__dict__", None) is r), None)
                if m: 
                    names = [q for q, v in r.items() if any(v is y for y in layer)]
                    print("  ROOT depth", d, m, names[:5]); 
        layer = [r for r in nxt if not any(getattr(mod, "__dict__", None) is r for mod in list(sys.modules.values()))]
    del o, layer, nxt
