#!/usr/bin/env python3
"""F5: hot water planned with the demand schedule on against off, at equal terms (golden scenarios).

RUN (export root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/dhw_schedule_cost.py
Schedule on concentrates the assumed daily draw into the windows; off spreads it by the raw hourly pattern. So three
solves per cell: on; off (as shipped); off_eq = off given ON's windowed pattern, i.e. the same draws.
Per solve: (DHW cost = import price x DHW kW x h, kWh, end tank degC, adj = cost - (T_end - T_end_on) x C_tank/COP x mean price).
Feasibility of off_eq for ON: its trajectory against ON's per-step requirement and ceiling, and space+DHW under max power.
ref = ON's own plan improved by a local search (drop, lower or move one block to a cheaper step) that keeps meeting
ON's requirement at least as well as ON's plan does (worst shortfall, total shortfall, ceiling, power), on ON's draws,
simulated by the planner's tank model. regret = on_adj - ref_adj. It is a lower bound on the planner's regret."""
import os, sys, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
from pathlib import Path
ROOT = Path(__file__).resolve()
while not (ROOT / "custom_components/heatpump_optimizer/manifest.json").is_file():
    ROOT = ROOT.parent
os.chdir(ROOT)
sys.path[:0] = [str(ROOT / p) for p in ("custom_components", "tests", "tests/hastub")]
import numpy as np
import golden
from heatpump_optimizer import dhw_planner as P

CAP = {}
_orig_build, _orig_make = P.DhwPlanner._build_dhw_requirements, golden.make


def _build(self, h, **k):
    plan, req = _orig_build(self, h, **k)
    CAP.setdefault("planner", (self, h))
    return plan, req


def _make(**k):
    CAP["d"] = _orig_make(**k)
    return CAP["d"]


P.DhwPlanner._build_dhw_requirements, golden.make = _build, _make
PROFILES = {"winter": ("winter_typical", "winter_cold"), "shoulder": ("shoulder", "shoulder"),
            "summer": ("summer_typical", "summer_warm"), "extreme": ("winter_extreme", "winter_cold"),
            "negative": ("summer_negative", "summer_warm"), "flat": ("flat", "winter_cold")}


def solve(prof, hours, tank, t0, on, pattern=None):
    CAP.clear()
    pr, we = PROFILES[prof]
    r = golden.capture(prof, dict(price_profile=pr, weather_profile=we, hours=hours,
                                  param_overrides={} if pattern is None else {"dhw_hourly_draw_pattern": pattern},
                                  state_overrides={"dhw_temperature": t0},
                                  config_overrides={"dhw_tank_volume": tank, "dhw_schedule_enabled": on}))
    opt = CAP["d"]["optimizer"]
    return r, opt, opt._dhw_requirement, CAP["planner"]


def cell(prof, hours, tank, t0):
    on, opt, req, (planner, h) = solve(prof, hours, tank, t0, True)
    pattern = opt.model.params.effective_dhw_draw_pattern()
    off, _, _, _ = solve(prof, hours, tank, t0, False)
    eq, oe, _, _ = solve(prof, hours, tank, t0, False, pattern)
    assert np.allclose(oe.model.params.effective_dhw_draw_pattern(), pattern)
    m, params = opt.model, opt.model.params
    n, dt = len(on["dhw_power_schedule"]), 0.25
    price = np.array(on["prices"][:n])
    s_on, s_off, s_eq = (np.array(x["dhw_power_schedule"]) for x in (on, off, eq))
    space = np.array(on["power_schedule"][:n])
    pmax = params.max_electrical_power
    draws = _orig_build(planner, h, p_max=pmax)[0].draw_rates

    seen = {}

    def temps(s):
        key = s.tobytes()
        if key not in seen:
            seen[key] = planner._dhw_plan_temps(s, t0, h.outdoor_temps, draws, dt, h.humidity)
        return seen[key]

    gaps = lambda s: np.maximum(P.hot_water_gaps(req, temps(s)), 0.0)
    cost = lambda s: float(np.sum(price * s) * dt)
    end_on = temps(s_on)[-1]
    per_k = (params.dhw_store.capacity_kwh_per_c / m.marginal_cop(float(np.mean(h.outdoor_temps)), "dhw", float(end_on))
             * float(np.mean(price)))
    adj = lambda s: cost(s) - (temps(s)[-1] - end_on) * per_k
    g_on = gaps(s_on)
    worst, total = g_on.max() + 0.02, g_on.sum() + 0.02
    top = max(params.dhw_max_temp, temps(s_on)[1:].max()) + 0.02
    room = np.maximum(pmax - space, s_on)
    lo = float(min([x for x in s_on if x > 0.05] + [1.0]))
    hi = float(max(s_on.max(), s_eq.max()))

    def ok(s):
        g = gaps(s)
        return (g.max() <= worst and g.sum() <= total and temps(s)[1:].max() <= top and bool(np.all(s <= room + 1e-6))
                and bool(np.all((s < 1e-9) | (s >= lo - 1e-6))))

    def improve(ref):
        best = adj(ref)
        cheap = sorted(range(n), key=lambda j: (price[j], -j))
        changed = True
        while changed:
            changed = False
            for j in sorted(np.where(ref > 0)[0], key=lambda j: (-price[j], j)):
                if ref[j] <= 0:
                    continue
                trials = []
                for level in (0.0, lo, ref[j] - 0.3):
                    if (level == 0 or level >= lo) and level < ref[j] - 1e-9:
                        new = ref.copy()
                        new[j] = level
                        trials.append(new)
                for k in [k for k in cheap if price[k] < price[j] - 1e-9][:8] + [j - 1, j + 1]:
                    if 0 <= k < n and k != j:
                        new = ref.copy()
                        new[k], new[j] = min(new[k] + new[j], hi, room[k]), 0.0
                        trials.append(new)
                for new in trials:
                    if new.tobytes() != ref.tobytes() and cost(new) < cost(ref) + 1.0 * per_k and adj(new) < best - 1e-4 and ok(new):
                        ref, best, changed = new, adj(new), True
                        break
        return ref

    assert ok(s_on), "ON plan fails its own standard"
    ref = improve(s_on.copy())
    CAP["moves"] = [(int(k), round(float(price[k]), 2), round(float(s_on[k]), 2), round(float(ref[k]), 2)) for k in np.where(np.abs(ref - s_on) > 1e-6)[0]]
    f = lambda s: (round(cost(s), 2), round(float(s.sum() * dt), 2), round(float(temps(s)[-1]), 1), round(float(adj(s)), 2))
    fo = lambda x, s: (round(cost(s), 2), round(float(s.sum() * dt), 2), round(float(x["dhw_temp_trajectory"][-1]), 1),
                       round(float(cost(s) - (x["dhw_temp_trajectory"][-1] - end_on) * per_k), 2))
    eq_t = np.array(eq["dhw_temp_trajectory"])
    eq_gap = float(np.max(P.hot_water_gaps(req, eq_t), initial=0.0))
    return dict(on=f(s_on), off=fo(off, s_off), eq=f(s_eq), ref=f(ref), sim_err=float(np.max(np.abs(temps(s_on) - on["dhw_temp_trajectory"]))),
                on_gap=float(g_on.max()), eq_gap=eq_gap,
                eq_feasible=bool(eq_gap <= worst and gaps(s_eq).sum() <= total and eq_t[1:].max() <= top
                                 and np.all(space + s_eq <= pmax + 1e-6)),
                regret=float(adj(s_on) - adj(ref)))


CELLS = ([(p, 24, v, 50.0) for p in PROFILES for v in (200.0, 300.0)]
         + [(p, 24, 200.0, t) for p in ("winter", "shoulder") for t in (45.0, 55.0)]
         + [(p, 48, 200.0, 50.0) for p in ("winter", "shoulder", "flat")])

if __name__ == "__main__":
    t = time.time()
    print("cell hours tank t0 | on | off | off_eq | ref  (cost, kWh, T_end, adj) | on_worst_gap_K off_eq_worst_gap_K off_eq_feasible | regret sim_err")
    rows = []
    for c in CELLS:
        r = cell(*c)
        rows.append((c, r))
        print(*c, "|", r["on"], "|", r["off"], "|", r["eq"], "|", r["ref"], "|", round(r["on_gap"], 2), round(r["eq_gap"], 2),
              r["eq_feasible"], "|", round(r["regret"], 2), round(r["sim_err"], 3), flush=True)
    mv = [r for c, r in rows if c[0] != "flat"]
    fl = [r for c, r in rows if c[0] == "flat"]
    print(f"RESULT cells={len(rows)} count")
    for key in ("off", "eq"):
        print(f"RESULT {key}_cheaper_adj_moving_prices={sum(r[key][3] < r['on'][3] - 0.01 for r in mv)} of {len(mv)}")
        print(f"RESULT {key}_cheaper_adj_flat={sum(r[key][3] < r['on'][3] - 0.01 for r in fl)} of {len(fl)}")
    print(f"RESULT off_eq_feasible_for_on={sum(r['eq_feasible'] for _, r in rows)} of {len(rows)}")
    for label, group in (("moving", mv), ("flat", fl)):
        pct = [100 * r["regret"] / r["on"][3] for r in group]
        print(f"RESULT regret_pct_{label}_median={np.median(pct):.1f} max={max(pct):.1f} cells_over_2pct={sum(p > 2 for p in pct)} of {len(pct)}")
    print(f"RESULT seconds={time.time() - t:.0f}")
