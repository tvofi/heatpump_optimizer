"""Take the four ledger.py early returns out by source text and compare with production on random and edge inputs."""
import sys, types, math, datetime as dt, pathlib
import numpy as np
from custom_components.heatpump_optimizer import ledger as L
SRC = pathlib.Path(L.__file__).read_text()
EDITS = {
 "null": [],
 "mean_of: whole early return": [("    if first is None or all(v == first for v in values):\n        return first\n", "")],
 "mean_of: keep None test": [("first is None or all(v == first for v in values)", "first is None")],
 "interval_parts: len==1": [("    if len(parts) == 1:\n        parts = [parts[0]._replace(hours=elapsed_hours)]\n", "")],
 "priced: no-surplus return": [("        if all(p.surplus is None for p in self.pieces):\n            return ((self.hours, of(self), None),)\n", "")],
 "bought: if share else": [("energy * (1.0 - share) if share else energy", "energy * (1.0 - share)")],
 "fee_sek: if share.. else": [("energy * (price - at_spot) if share and part.spot is not None else bought * part.fee", "energy * (price - at_spot)")],
}
def load(edits, i):
    s = SRC
    for a, b in edits: assert s.count(a) == 1, a; s = s.replace(a, b)
    m = types.ModuleType(f"custom_components.heatpump_optimizer._l{i}"); m.__package__ = "custom_components.heatpump_optimizer"; m.__file__ = L.__file__
    sys.modules[m.__name__] = m; exec(compile(s, L.__file__, "exec"), m.__dict__); return m
T0 = dt.datetime(2026, 1, 31, 22, 7, tzinfo=dt.timezone.utc)
def flat(x):
    if isinstance(x, dict): return [v for k in sorted(x, key=str) for v in [k, *flat(x[k])]]
    if isinstance(x, (list, tuple)): return [len(x)] + [v for y in x for v in flat(y)]
    return [x]
def case(m, i, elapsed_kind, total_kind):
    r = np.random.default_rng([i, 5])
    none = lambda v, p: None if r.random() < p else v
    steps = [(T0 + dt.timedelta(minutes=15*k), none(float(r.uniform(-1, 3)), .08), none(float(r.choice([0, .3, .45])), .05), none(float(r.uniform(0, 3)), .1),
              None if i % 3 == 0 else none(float(max(0, r.normal(1, 2))), .2)) for k in range(-1, 9)]
    if i % 4 == 0: steps = [(s[0], 1.1, .3, 1.1, s[4]) for s in steps]
    pend = {"when": T0, "price_steps": steps, "pv_export_price": .5, "space_reason": None, "dhw_reason": None}
    if i % 7 == 0: pend = {"when": T0, "spot_price": 1.3, "grid_fee": .3, "price_steps": []}
    el = {"random": float(r.uniform(.05, 2)), "zero": 0.0, "tiny": 1e-12}[elapsed_kind]
    z = 0.0 if total_kind == "zero" else 1.0
    out = []
    try:
        parts = m.interval_parts(pend, el); led = m.MonthlyLedger()
        out += flat([[p.hours, p.spot, p.fee, p.scenario_price, p.priced(), p.priced(scenario=True), p.priced(fee=False)] for p in parts])
        out.append(m.interval_paid_price(pend, parts, 3.0*z))
        for p in parts:
            got = m.book_metered(led, p, m.Metered(3.*el*z, 1.*el*z, .3*z, ("", 0.0), 3.0*z), p.hours/el if len(parts) > 1 else 1.0, pend)
            out += flat(got)
        out += flat(led.as_dict())
    except Exception as e:
        out.append(f"RAISE {type(e).__name__}")
        if TRACE: import traceback; TRACE.pop(); traceback.print_exc(limit=-3)
    return out
TRACE = []
def nan(v): return isinstance(v, (float, np.floating)) and v != v
def cmp(x, y):
    if len(x) != len(y): return "shape"
    worst = 0.0
    for u, v in zip(x, y):
        if (u is None) != (v is None) or isinstance(u, str) != isinstance(v, str): return "kind"
        if u is None or (nan(u) and nan(v)) or u == v: continue
        if nan(u) != nan(v) or isinstance(u, str): return "kind"
        worst = max(worst, abs(u - v) / max(abs(u), abs(v), 1e-3))
    return worst
def direct(m):
    mk = lambda **k: m.SettledPart(T0, k.get("h", 1.0), k.get("s", 1.0), .3, 1.0, k.get("p", ()))
    z = m.Piece(0.0, 1.0, .3, 1.0, None)
    probes = {"_mean_of([],[])": lambda: m._mean_of([], []), "_mean_of zero hours": lambda: m._mean_of([1.0, 1.0], [0.0, 0.0]),
      "_mean_of [None,..]": lambda: m._mean_of([None, None], [1, 1]), "priced pieces=()": lambda: mk().priced(),
      "drawn(priced pieces=())": lambda: m.drawn(mk().priced(), .5, 3.0), "drawn(zero-hour piece)": lambda: m.drawn(mk(h=0.0, p=(z,)).priced(), .5, 3.0),
      "interval_parts 0 h": lambda: [(p.hours, p.spot) for p in m.interval_parts({"when": T0, "spot_price": 1.0}, 0.0)],
      "interval_parts -1 h": lambda: [(p.hours, p.spot) for p in m.interval_parts({"when": T0, "spot_price": 1.0}, -1.0)],
      "paid_price parts=[]": lambda: m.interval_paid_price({}, [], 3.0)}
    out = {}
    for k, f in probes.items():
        try: out[k] = repr(f())
        except Exception as e: out[k] = type(e).__name__
    return out
base = load([], "base"); base_direct = direct(base)
for n, (name, edits) in enumerate(EDITS.items()):
    m = load(edits, n)
    print("##", name)
    for ek, tk, N in (("random", "normal", 3000), ("random", "zero", 500), ("zero", "normal", 500), ("tiny", "normal", 200)):
        res = [(cmp(case(base, i, ek, tk), case(m, i, ek, tk))) for i in range(N)]
        nums = [v for v in res if not isinstance(v, str)]
        errs = sorted({x for i in range(N) for x in case(m, i, ek, tk) if isinstance(x, str) and x.startswith("RAISE")})
        print(f"  elapsed={ek} total={tk} n={N} shape/kind_changed={len(res)-len(nums)} numeric_differ={sum(v>0 for v in nums)} max_rel={max(nums, default=0):.2g} raises={errs}")
    d = direct(m)
    for k in d:
        if d[k] != base_direct[k]: print(f"  edge {k}: production={base_direct[k]} removed={d[k]}")
print("production edges:", base_direct)
