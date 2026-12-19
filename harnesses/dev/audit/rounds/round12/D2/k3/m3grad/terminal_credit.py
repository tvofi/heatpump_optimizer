"""M3 terminal-credit: the terminal cost's sign and magnitude vs a re-solved continuation.

Metric (one line): per golden scenario and per store s, with E the plan's end state,
ratio_s = dT_s / dV_s where dT_s = T(E with s colder by delta) - T(E) is the change of the
objective's terminal cost (``HeatPumpOptimizer._terminal_cost`` scalar closure, captured from
the solve itself) and dV_s = V(E_s^-) - V(E) is the change of the optimal objective
(``OptimizationResult.objective_value``) of a continuation solve started from that end state
over the NEXT horizon of the same scenario profile (golden.make at 2x hours, second half).
Sign identity: dT_s >= 0 and dV_s >= 0 (a colder end costs more). Magnitude identity:
ratio_s in [0.5, 2]. Also prints T(E), the per-store end temperature vs its settlement cap.
delta = 0.5 K (DELTA env); stores: room (upper+lower+room together in two-zone), slab,
buffer (only where buffer_is_store).

Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3grad/terminal_credit.py [scenario ...]
          --perturb: mock.patch _REFILL_PRICE_QUANTILE 0.25 -> 1.0 (refill at the window max):
          dT and ratio must rise wherever the end is below cap.
          --perturb-solarcap: mock.patch optimizer.slab_settlement_cap to deduct the horizon's mean
          solar gain (kW, the ``solar_gains`` _terminal_cost receives) from the slab's sustaining
          demand, as hold_demand_kw already does for the buffer; the whole cell (plan and
          continuation) runs under the patch: in mild cells the slab dT and ratio must fall.
Expected (measured at baseline): dT never has the wrong sign (0/50 cells, every store/side); the
          slab warm-side ratio over the 39 winter_cold non-flat cells (|dV|<50) has median 0.694
          (range 0.391..12.53; 35/39 below 0.85; leave-best-out median 0.691); flat-price cells
          ~1.0-1.15. winter_single_no_dhw slab warm 0.724 +-0.02 -> 1.270 under --perturb;
          flat_prices room warm 1.153 in both arms (null).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674   Machine: shared Linux sandbox (x86_64)
Count key: the production terminal closure's value and the production objective_value.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys
import time
import json
from dataclasses import replace
from datetime import timedelta
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
from unittest import mock

import numpy as np

import golden
from heatpump_optimizer import optimizer as O

PERTURB = "--perturb" in sys.argv
SOLARCAP = "--perturb-solarcap" in sys.argv
STASH = {"solar": 0.0}
argv = [a for a in sys.argv[1:] if not a.startswith("--")]
names = argv or list(golden.SCENARIOS)
DELTA = float(os.environ.get("DELTA", "0.5"))


def run_capture(name):
    rec = {"tc": [], "opt": []}
    origT = O.HeatPumpOptimizer._terminal_cost
    origO = O.HeatPumpOptimizer.optimize

    def wt(self, *a, **k):
        out = origT(self, *a, **k)
        rec["tc"].append((a, k, out))
        return out

    def wo(self, *, inputs):
        res = origO(self, inputs=inputs)
        rec["opt"].append((self, inputs, res))
        return res

    with mock.patch.object(O.HeatPumpOptimizer, "_terminal_cost", wt), \
         mock.patch.object(O.HeatPumpOptimizer, "optimize", wo):
        golden.capture(name, golden.SCENARIOS[name])
    return rec


def end_state(res, st0):
    def last(a, d):
        return float(a[-1]) if a else d
    return dict(
        room_temperature=last(res.room_temp_trajectory, st0.room_temperature),
        slab_temperature=last(res.slab_temp_trajectory, st0.slab_temperature),
        upper_floor_temperature=last(res.upper_temp_trajectory, st0.upper_floor_temperature),
        lower_floor_temperature=last(res.lower_temp_trajectory, st0.lower_floor_temperature),
        buffer_tank_temperature=last(res.buffer_temp_trajectory, st0.buffer_tank_temperature),
        dhw_temperature=last(res.dhw_temp_trajectory, st0.dhw_temperature),
        wood_tank_temperature=(last(res.wood_temp_trajectory, st0.wood_tank_temperature)
                               if res.wood_temp_trajectory else st0.wood_tank_temperature),
    )


STORE_FIELDS = {
    "room": ("room_temperature", "upper_floor_temperature", "lower_floor_temperature"),
    "slab": ("slab_temperature",),
    "buffer": ("buffer_tank_temperature",),
}


def tcost(closure, e):
    one = lambda v: np.array([v])
    return float(closure(one(e["room_temperature"]), one(e["slab_temperature"]),
                         one(e["upper_floor_temperature"]), one(e["lower_floor_temperature"]),
                         one(e["buffer_tank_temperature"])))


def _solarcap_patches():
    orig_ssc = O.slab_settlement_cap
    orig_tc = O.HeatPumpOptimizer._terminal_cost

    def ssc(params, target, out_mean, room_heat_kw=None):
        sol = STASH["solar"]
        if sol > 0.0:
            a, b = (0.0, 0.0) if room_heat_kw is None else room_heat_kw
            room_heat_kw = (a, b + sol)
        return orig_ssc(params, target, out_mean, room_heat_kw)

    def tc(self, prices, outdoor_temps, solar_gains=None, *a, **k):
        STASH["solar"] = float(np.mean(solar_gains)) if solar_gains is not None and len(solar_gains) else 0.0
        return orig_tc(self, prices, outdoor_temps, solar_gains, *a, **k)

    return [mock.patch.object(O, "slab_settlement_cap", ssc),
            mock.patch.object(O.HeatPumpOptimizer, "_terminal_cost", tc)]


def main():
    if SOLARCAP:
        for pt in _solarcap_patches():
            pt.start()
    out = {}
    t0 = time.process_time(); tt0 = time.thread_time()
    for name in names:
        rec = run_capture(name)
        opt, inputs, res = rec["opt"][0]
        closure = rec["tc"][0][2][0]
        spec = golden.SCENARIOS[name]
        n = len(inputs.forecast.prices)
        hours = spec.get("hours", 24)
        b2 = golden.make(**{**spec, "hours": 2 * hours})
        fc = inputs.forecast
        nxt = dict(prices=b2["prices"][n:2 * n], outdoor_temps=b2["outdoor"][n:2 * n],
                   wind_speeds=b2["wind"][n:2 * n], precipitation=b2["rain"][n:2 * n],
                   solar_radiation=b2["solar"][n:2 * n])
        if name in golden.SNOW_SCENARIOS:
            nxt["precipitation"] = nxt["precipitation"] * 1.0
        fc2 = replace(fc, **nxt)
        E = end_state(res, inputs.state)
        T0 = tcost(closure, E)
        params = opt.model.params
        stores = ["room", "slab"] + (["buffer"] if params.buffer_is_store else [])

        def V(e):
            st = replace(inputs.state, **{k: v for k, v in e.items() if v is not None},
                         outdoor_temperature=float(nxt["outdoor_temps"][0]))
            inp = replace(inputs, state=st, forecast=fc2,
                          start_time=(inputs.start_time + timedelta(hours=hours)) if inputs.start_time else None)
            r2 = O.HeatPumpOptimizer.optimize(opt, inputs=inp)
            return float(r2.objective_value), float(r2.predicted_cost)

        with mock.patch.object(O, "_REFILL_PRICE_QUANTILE", 1.0 if PERTURB else O._REFILL_PRICE_QUANTILE):
            # re-capture the closure under the perturbation (its price is fixed at build time)
            if PERTURB:
                a, k, _ = rec["tc"][0]
                closure = O.HeatPumpOptimizer._terminal_cost(opt, *a, **k)[0]
                T0 = tcost(closure, E)
            V0, C0 = V(E)
            cell = {"T0": T0, "V0": V0, "stores": {}}
            caps = opt._settlement_caps(np.asarray(fc.outdoor_temps[:n], float), humidity=fc.humidity,
                                        room_heat_kw=fc.room_heat_kw) if hasattr(opt, "_settlement_caps") else {}
            for s in stores:
                row = {}
                for sign in (-1, +1):
                    e2 = dict(E)
                    for f in STORE_FIELDS[s]:
                        e2[f] = E[f] + sign * DELTA
                    dT = tcost(closure, e2) - T0
                    Vs, Cs = V(e2)
                    row["cold" if sign < 0 else "warm"] = dict(dT=dT, dV=Vs - V0, dC=Cs - C0)
                endv = E[STORE_FIELDS[s][0]] if s != "room" or not params.two_zone_enabled else \
                    0.5 * (E["upper_floor_temperature"] + E["lower_floor_temperature"])
                capv = caps.get(s, caps.get("room")) if isinstance(caps, dict) else None
                row["end"] = endv; row["cap"] = capv
                cell["stores"][s] = row
                c, w = row["cold"], row["warm"]
                rc = c["dT"] / c["dV"] if abs(c["dV"]) > 1e-9 else float("nan")
                rw = (-w["dT"]) / (-w["dV"]) if abs(w["dV"]) > 1e-9 else float("nan")
                print(f"CELL {name} store={s} end={endv:.3f} cap={capv if capv is None else round(float(capv),3)} "
                      f"cold: dT={c['dT']:.4f} dV={c['dV']:.4f} dC={c['dC']:.4f} ratio={rc:.3f} | "
                      f"warm: dT={w['dT']:.4f} dV={w['dV']:.4f} dC={w['dC']:.4f} ratio={rw:.3f}")
        print(f"CELL {name} T0={T0:.4f} V0={V0:.4f} C0={C0:.4f}")
        out[name] = cell
    # aggregates
    def collect(side, s):
        v = {}
        for nm, c in out.items():
            if s in c["stores"]:
                d = c["stores"][s][side]
                if abs(d["dV"]) > 1e-9:
                    v[nm] = d["dT"] / d["dV"]
        return v
    for s in ("room", "slab", "buffer"):
        for side in ("cold", "warm"):
            v = collect(side, s)
            if not v:
                continue
            arr = np.array(list(v.values()))
            sign_bad = [nm for nm, c in out.items() if s in c["stores"] and
                        ((c["stores"][s][side]["dT"] < -1e-9) if side == "cold" else (c["stores"][s][side]["dT"] > 1e-9))]
            vneg = [nm for nm, c in out.items() if s in c["stores"] and
                    ((c["stores"][s][side]["dV"] < -1e-6) if side == "cold" else (c["stores"][s][side]["dV"] > 1e-6))]
            hi = max(v, key=v.get); lo = min(v, key=v.get)
            print(f"RESULT {s}_{side}_ratio_median={np.median(arr):.4f} ratio")
            print(f"RESULT {s}_{side}_ratio_min={arr.min():.4f} ratio ({lo})")
            print(f"RESULT {s}_{side}_ratio_max={arr.max():.4f} ratio ({hi})")
            print(f"RESULT {s}_{side}_cells={arr.size}")
            print(f"RESULT {s}_{side}_dT_wrong_sign={len(sign_bad)} cells {sign_bad[:6]}")
            print(f"RESULT {s}_{side}_dV_wrong_sign={len(vneg)} cells {vneg[:6]}")
            print(f"RESULT {s}_{side}_dT_zero={sum(1 for nm,c in out.items() if s in c['stores'] and abs(c['stores'][s][side]['dT'])<1e-12)} cells")
    print(f"RESULT perturbed={int(PERTURB)} solarcap={int(SOLARCAP)}")
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-tt0,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [l for l in open('/proc/vmstat') if l.startswith('pswpin')][0].split()[1]
    except Exception:
        sw = "na"
    print(f"RESULT swapins={sw}")
    import tempfile
    p = os.path.join(tempfile.mkdtemp(), "terminal_credit.json")
    json.dump(out, open(p, "w"), indent=1, default=float)
    print(f"# per-cell json: {p}")


main()
