"""python3 h_exact.py <tree>: take small added branches out by source text, run both arms on the same probes and
report the largest relative difference. A take-out that changes nothing (0) or only the last bits (<1e-9) serves nobody.
Null: the unpatched module against itself, and one planted needless branch against its take-out."""
import sys, types, pathlib, importlib, itertools, datetime as dt, numpy as np
R = pathlib.Path(sys.argv[1]) / "custom_components/heatpump_optimizer"
def load(tag, edits):
    pkg = types.ModuleType(tag); pkg.__path__ = [str(R)]; sys.modules[tag] = pkg
    for mod, reps in edits.items():
        s = (R / f"{mod}.py").read_text()
        for a, b in reps: assert s.count(a) == 1, (mod, a, s.count(a)); s = s.replace(a, b)
        m = types.ModuleType(f"{tag}.{mod}"); m.__package__ = tag; m.__file__ = str(R / f"{mod}.py"); sys.modules[m.__name__] = m; setattr(pkg, mod, m)
        exec(compile(s, m.__file__, "exec"), m.__dict__)
    return lambda n: importlib.import_module(f"{tag}.{n}")
T0 = dt.datetime(2026, 1, 31, 22, 7, tzinfo=dt.timezone.utc)
def flat(x):
    if isinstance(x, dict): return [v for k in sorted(x, key=str) for v in flat(x[k])]
    if isinstance(x, (list, tuple)): return [v for y in x for v in flat(y)]
    return [x]
def ledger(L):
    m = L("ledger"); r = np.random.default_rng(1); out = []
    for i in range(400):
        steps = [(T0 + dt.timedelta(minutes=15 * k), None if r.random() < .05 else float(r.uniform(-.1, 3)), float(r.choice([0, .3, .45])), float(r.uniform(0, 3)),
                  None if i % 3 == 0 else float(max(0, r.normal(1, 2)))) for k in range(-1, 9)]
        pend = {"when": T0, "price_steps": steps, "pv_export_price": .5, "space_reason": None, "dhw_reason": None}
        el = float(r.uniform(.1, 2)); led = m.MonthlyLedger(); parts = m.interval_parts(pend, el)
        for p in parts:
            got = m.book_metered(led, p, m.Metered(energy_kwh=3. * el, dhw_kwh=1. * el, dhw_share=.3, resistive=("", 0.0), draw_kw=3.0), p.hours / el, pend)
            out += flat(got) + [p.hours, p.spot, p.fee]
        out += flat(led.as_dict()); out.append(m.interval_paid_price(pend, parts, 3.0))
    return out
def pv(L):
    m = L("pv"); r = np.random.default_rng(2); out = []
    for i in range(300):
        p, d, s = r.uniform(-1, 3, 96), np.clip(r.normal(2, 2, 96), 0, None), np.clip(r.normal(0, 2, 96), 0, None) * (i % 4 > 0)
        out += list(m.paid_price(p, .4, d, s)) + [m.paid_price(float(p[0]), .4, float(d[0]), float(s[0]))]
    return out
def gaps(L):
    m = L("fabric_learning"); return [m.longest_sample_hours(float(i)) for i in range(5, 121, 5)]
C = [
 ("null: nothing out", ledger, {}, {}),
 ("PLANTED longest_sample_hours: 60-minute branch", gaps,
  {"fabric_learning": [("    return max(floor, 1.25 * interval_min / 60.0)", "    if interval_min == 60.0:\n        return max(floor, 1.25)\n    return max(floor, 1.25 * interval_min / 60.0)")]}, {}),
 ("ledger 299: bought", ledger, {}, {"ledger": [("energy * (1.0 - share) if share else energy", "energy * (1.0 - share)")]}),
 ("ledger 301: fee_sek two formulas", ledger, {}, {"ledger": [("energy * (price - at_spot) if share and part.spot is not None else bought * part.fee", "energy * (price - at_spot)")]}),
 ("ledger _mean_of: all equal", ledger, {}, {"ledger": [("first is None or all(v == first for v in values)", "first is None")]}),
 ("ledger interval_parts: one part", ledger, {}, {"ledger": [("    if len(parts) == 1:\n        parts = [parts[0]._replace(hours=elapsed_hours)]\n", "")]}),
 ("ledger priced: no surplus in one stretch", ledger, {}, {"ledger": [("        if all(p.surplus is None for p in self.pieces):", "        if not self.pieces:")]}),
 ("pv paid_price: nothing covered", pv, {}, {"pv": [("    if not np.any(share):\n        return import_price\n", "")]}),
]
for i, (name, probe, a, b) in enumerate(C):
    try:
        x, y = probe(load(f"a{i}", a)), probe(load(f"b{i}", b))
        nan = lambda v: v is None or (isinstance(v, (float, np.floating)) and v != v)
        d = [0.0 if (nan(u) and nan(v)) or u == v else (float("inf") if nan(u) != nan(v) or isinstance(u, str) else abs(u - v) / max(abs(u), abs(v), 1e-3)) for u, v in zip(x, y)]
        print(f"{name}\tvalues={len(x)}\tlen_equal={len(x)==len(y)}\tdiffer={sum(e>0 for e in d)}\tmax_rel={max(d):.3g}")
    except Exception as e: print(f"{name}\tERROR {type(e).__name__}: {e}")
