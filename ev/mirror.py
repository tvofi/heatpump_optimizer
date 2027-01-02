"""The mirrored house (floor heating below, radiators above, a loop sensor): each repair alone, the pair s+b and the join against main."""
import json, os
from collections import Counter
H = os.environ.get("JOIN_OUT", os.environ["JOIN_OUT"]) + "/h"
NOISE = {".payload.solve_time_ms", ".payload.peak_threshold_kw", "let_land_first"}
def load(t, acc):
    d = json.load(open(f"{H}/{t}__day-mirror__{acc}.json")); assert not d["failed"], d["failed"]
    return {(tag, k): v for tag, _, x in d["rows"] for k, v in x.items()}
def same(a, b):
    try: return abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(a)))
    except (TypeError, ValueError): return a == b
R = {t: load(t, "live") for t in ("main", "s", "l", "b", "sb", "slb")} | {"tslb": load("tslb", "none_live")}
g = lambda t, k: R[t].get(k, "<absent>")
D = lambda a, b: {k for k in R[a].keys() | R[b].keys() if k[1] not in NOISE and not same(g(a, k), g(b, k))}
print("values a run:", {t: len(R[t]) for t in R})
for a, b in (("main", "s"), ("main", "l"), ("main", "b"), ("sb", "slb"), ("slb", "tslb")):
    d = D(a, b); print(f"{b} against {a}: {len(d)} values differ", dict(Counter(k[1] for k in d).most_common(5)))
J = D("main", "slb"); al = {m: D("main", m) for m in "sb"}
own = [k for k in J if any(k in al[m] and same(g(m, k), g("slb", k)) for m in "sb")]; rest = [k for k in J if k not in set(own)]
only = [k for k in rest if not any(k in al[m] for m in "sb")]
print(f"the join differs from main in {len(J)} values: {len(own)} are one member's own, {len(rest) - len(only)} combine s and b, {len(only)} change only in the join; equal to the pair s+b: {sum(same(g('sb', k), g('slb', k)) for k in rest)} of {len(rest)}")
for k in sorted(only)[:12]: print("   only", k, {t: str(g(t, k))[:40] for t in ("main", "s", "b", "sb", "slb")})
print("  not equal to the pair:", [(k, {t: str(g(t, k))[:40] for t in ("main", "s", "b", "sb", "slb")}) for k in rest if not same(g("sb", k), g("slb", k))][:6])
T = ("main", "s", "l", "b", "sb", "slb", "tslb")
for t in dict.fromkeys(k[0] for k in R["main"]):
    if (t, ".block.on") not in R["main"]: continue
    num = lambda r, k: "-" if r.get((t, k)) is None else f"{r[(t, k)]:.1f}"
    sign = lambda r: "." if not r.get((t, ".block.on")) else "r" if r.get((t, ".block.held_off.space")) else "1"
    print(f"  {t[:30]:30s} block {' '.join(sign(R[x]) for x in T)} | plan kWh {' '.join(num(R[x], '.payload.space_plan.total_energy_kwh') for x in T)} | slab {' '.join(num(R[x], '.state.slab_temperature') for x in T)}")
