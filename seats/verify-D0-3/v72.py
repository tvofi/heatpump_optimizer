"""D0-s3-72, independent. Metric: on the shipped figure itself, d_sav = predicted_savings(production) - predicted_savings with the
buffer's survival applied inside _deferred_energy_cost (SEK per 24 h plan); and the TRUTH test: the end gap's real worth,
V = cost of the next 48 h continued from the reference's end state - same from the plan's end state (closed loop, re-planned 2 h),
against what each settlement law booked for that gap (err_prod, err_surv, SEK).
Null: the plain plant (no store): d_sav must be 0; the plan must be identical in both arms.
Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D0-3/v72.py   Hooks HeatPumpOptimizer._deferred_energy_cost, _settle_horizon."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import *
from unittest import mock
from concurrent.futures import ProcessPoolExecutor
HPO = om.HeatPumpOptimizer; DEC, SET, SUR, GAP = HPO._deferred_energy_cost, HPO._settle_horizon, HPO._buffer_survival, HPO._start_gap_cost
def solve(c, mode):
    """mode: prod | all (every settlement call) | end (the end gap only)"""
    box = dict(s=1.0, depth=0, ends=None, off=False, house=None); P = type(c.model.params); m0 = c.model.params.buffer_tank_thermal_mass
    def sur(self, *a, **k): box["s"] = SUR(self, *a, **k); return box["s"]
    def dec(self, *a, **k):
        if mode == "prod" or box["off"]: return DEC(self, *a, **k)
        with mock.patch.object(P, "buffer_tank_thermal_mass", property(lambda _: m0 * box["s"])): return DEC(self, *a, **k)
    def gap(self, *a, **k):
        box["off"] = mode == "end"
        try: return GAP(self, *a, **k)
        finally: box["off"] = False
    def setl(self, h, w, rt, be, oe, *a, **k):
        box["ends"] = (be, oe); caps = self._settlement_caps(h.outdoor_temps, humidity=h.humidity, room_heat_kw=h.room_heat_kw)
        box["house"] = self._deferred_energy_cost(be, oe, h.money_prices, h.outdoor_temps, caps=caps, humidity=h.humidity)
        return SET(self, h, w, rt, be, oe, *a, **k)
    with mock.patch.multiple(HPO, _buffer_survival=sur, _deferred_energy_cost=dec, _settle_horizon=setl, _start_gap_cost=gap):
        r = c.opt.optimize(inputs=c.inputs(c.s0, 0))
    return r, box
def run(job):
    price, wx, plant, truth = job; w0, t0 = time.process_time(), time.thread_time()
    res = {}
    for m in ("prod", "all", "end"): res[m] = solve(Cell(price, wx, plant, days=3), m)
    r, b = res["prod"]
    o = dict(job=job, surv=b["s"], sav={m: float(x[0].predicted_savings) for m, x in res.items()}, pct=float(r.savings_percentage),
             base=float(r.baseline_cost), same=all(np.array_equal(r.power_schedule, x[0].power_schedule) for x in res.values()),
             house={m: float(x[1]["house"]) for m, x in res.items()}, ends=[round(e.buffer_tank_temperature, 1) for e in b["ends"]])
    if truth:
        c = Cell(price, wx, plant, days=3); cost = []; fin = []
        for e in b["ends"]:
            sp, _, st = c.loop(2.0, state=e, k0=96, steps=192); cost.append(c.bill(sp, 96)); fin.append(st[-1])
        p = c.model.params
        rest = sum(m * (getattr(fin[0], n) - getattr(fin[1], n)) for m, n in ((p.room_thermal_mass, "room_temperature"), (p.slab_thermal_mass, "slab_temperature"), (p.buffer_tank_thermal_mass if plant != "plain" else 0.0, "buffer_tank_temperature")))
        o["V"] = -(cost[0] - cost[1]); o["rest_kwh"] = float(rest)
    o["tf"] = (time.process_time()-w0)/max(1e-9, time.thread_time()-t0)
    return o
if __name__ == "__main__":
    PR = ("winter_typical","winter_extreme","winter_moderate","summer_typical","summer_negative","shoulder","flat"); WX = ("winter_cold","winter_mild","shoulder","summer_warm","summer_cool")
    tr = {("winter_typical","winter_mild"),("winter_extreme","shoulder"),("winter_moderate","shoulder"),("summer_typical","summer_warm"),("shoulder","shoulder"),("winter_extreme","winter_mild"),("summer_typical","summer_cool"),("flat","shoulder")}
    jobs = [(p, w, "valve-storage", (p, w) in tr) for p in PR for w in WX] + [("winter_typical","winter_mild","plain",False),("summer_typical","summer_warm","plain",False)]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(run, jobs))
    for o in R:
        s = o["sav"]; x = f" | end gap worth V={o['V']:+.3f} booked prod={o['house']['prod']:+.3f} surv={o['house']['all']:+.3f} left={o['rest_kwh']:+.2f}kWh" if "V" in o else ""
        print(f"CELL {'/'.join(o['job'][:3])} surv={o['surv']:.3f} ends ref/plan={o['ends']} savings={s['prod']:.3f} ({o['pct']:.1f}% of {o['base']:.2f}) all={s['all']:.3f} end={s['end']:.3f} same_plan={o['same']}{x}")
    S = [o for o in R if o["job"][2] != "plain"]
    for m in ("all", "end"):
        d = np.array([o["sav"]["prod"] - o["sav"][m] for o in S]); a = np.sort(np.abs(d))
        print(f"RESULT d_sav_{m}_mean={d.mean():.4f} SEK\nRESULT d_sav_{m}_absmean={a.mean():.4f} SEK\nRESULT d_sav_{m}_absmax={a[-1]:.4f} SEK\nRESULT d_sav_{m}_absmean_drop_best={a[:-1].mean():.4f} SEK\nRESULT d_sav_{m}_cells_over_0.1={int((a>0.1).sum())} of {len(a)}")
    T = [o for o in S if "V" in o]
    print(f"RESULT err_prod={np.mean([abs(o['house']['prod']-o['V']) for o in T]):.4f} SEK over {len(T)}\nRESULT err_surv={np.mean([abs(o['house']['all']-o['V']) for o in T]):.4f} SEK")
    print(f"RESULT null_plain={max(abs(o['sav']['prod']-o['sav']['all']) for o in R if o['job'][2]=='plain'):.6f} SEK")
    Meter().report(max(o["tf"] for o in R))
