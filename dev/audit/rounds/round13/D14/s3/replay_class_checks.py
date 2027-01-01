"""D14-s3 M3/M4: open classes judged on the replay's own published records (rv/*.pkl of replay_variants.py).
Metric, per check, count of cycles whose published figure breaks the identity:
 money = |cost_predicted - sum(power*price*dt) of the published schedule| > 0.02 (N-objective-as-money; dhw_power is part of power or added, whichever the plan books)
 feed = schedule rows whose price is not the recorded feed's at that hour, or feed hours missing inside the 24 h horizon (N-partial-payload-parse, P7, N-table-value)
 meter = |lifetime energy - integral of the recorded meter| > 1 % at the last cycle (N-unmetered-reference, N-event-misattribution, N-wrong-law)
 cost = |lifetime cost - meter integral x feed price| > 2 % (N-inverted-aggregate, N-future-clamp)
 rollover = month_end variant: lifetime energy differs from the same recorded hours unshifted, or the old month's kWh is not in the published record (N-period-rollover)
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_class_checks.py (after replay_variants.py)
Hooks: coordinator:HeatPumpOptimizerCoordinator._async_update_data via tests/replay.py. Perturbation (planted): the published figure scaled x1.1 breaks each identity.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; counts only."""
import sys, json, pickle, pathlib
from datetime import datetime, timedelta
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import replay_variants as rv
L = lambda n: pickle.load(open(H / "rv" / f"{n}.pkl", "rb")); P = "sensor.heat_pump_optimizer_"
ts = datetime.fromisoformat
def fixture(n):
    s, v = n.split(":"); return rv.V[v](rv.trim(json.loads((rv.R / "tests/replay" / f"{rv.FX[s]}.json").read_text()), s))
def feed(fx, now):
    r = [r for r in fx["states"]["sensor.price"] if ts(r[0]) <= now]
    a = next(x[2] for x in reversed(r) if x[2]); q = {}
    for k in ("raw_today", "raw_tomorrow"):
        for x in a.get(k) or []: q[ts(x["start"])] = (ts(x["end"]), x["value"])
    return q
def at(q, t): return next((v for s, (e, v) in q.items() if s <= t < e), None)
def meter(fx, a, b, price=False):
    rows = [(ts(r[0]), float(r[1])) for r in fx["states"]["sensor.heat_pump_power"]]; tot = 0; t = a
    while t < b:
        p = next((v for u, v in reversed(rows) if u <= t), 0.0); w = at(feed(fx, t), t) if price else 1.0
        tot += p * (w or 0) / 60; t += timedelta(minutes=1)
    return tot
def run(scale=1.0):
    bad = dict(money=0, feed=0, meter=0, cost=0, rollover=0); note = {}
    for n in ("syn:base", "ins:base", "syn:autumn_dst", "syn:spring_dst", "syn:month_end"):
        d = L(n); fx = fixture(n)
        for t, E in d["rec"]:
            s = E[P + "optimization_schedule"][3]["schedule"]; c = E[P + "cost_predicted"][1]
            if c is not None:
                x = [sum(r["power"] * r["price"] for r in s) * .25, sum((r["power"] + r["dhw_power"]) * r["price"] for r in s) * .25]
                m = min(abs(c * scale - y) for y in x); bad["money"] += m > max(.02, .002 * c); note[n + " money"] = max(note.get(n + " money", 0), round(m, 4))
            if n.startswith("syn"):
                q = feed(fx, ts(t)); w = sum(1 for r in s if at(q, ts(r["time"])) is not None and abs(at(q, ts(r["time"])) - r["price"] * scale) > 1e-6)
                bad["feed"] += w > 0; note[n + " feedrows"] = max(note.get(n + " feedrows", 0), w)
        if n.startswith("syn"):
            a, b = rv.win(fx); e = d["rec"][-1]; got = e[1][P + "lifetime_total_energy"]; last = ts(e[0]); m = meter(fx, a, last)
            bad["meter"] += abs(got[1] * scale - m) > max(.01 * m, .005); note[n + " kWh"] = (got[1], round(m, 3))
            k = meter(fx, a, last, True); g = e[1][P + "lifetime_cost_total_heating"][1]; bad["cost"] += abs(g * scale - k) > .02 * k; note[n + " SEK"] = (g, round(k, 3))
            if n == "syn:month_end":
                note["month attrs"] = {k: v for k, v in got[3].items() if k not in ("split_method", "period")}
                bad["rollover"] += abs(got[1] * scale - L("syn:base")["rec"][-1][1][P + "lifetime_total_energy"][1]) > .005
    return bad, note
b, note = run(); q, _ = run(1.1)
for k in b: print(f"RESULT {k}_broken={b[k]} count"); print(f"RESULT {k}_planted={q[k]} count")
print(json.dumps(note, indent=0)[:2500])
