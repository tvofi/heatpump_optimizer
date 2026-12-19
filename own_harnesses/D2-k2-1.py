"""V2 own harness, D2-k2-1.  Run from the worktree root:
  PYTHONPATH=tests/hastub:. python3 SCR/own/D2-k2-1.py [--floorfix]
Metric: over full 24h optimize() solves (tests/golden.make builder, winter_cold weather,
price profiles winter_typical/winter_extreme/flat, dhw_setpoint 55/65, derate d), the
number of steps with a positive hot-water draw whose published hot-water COP
(heat_price.dhw_heat_cops(result, params, partload_factor), the coordinator's own call)
is < 1, plus the electrical kWh the plan spends at such steps and the minimum COP.
Also direct: store_step energy balance at p_max, 65 C tank, -16 C: heat into store / kWh.
--floorfix monkeypatches the fix shape (floor the derated product at 1.0) in
thermal_model.heat_per_cop_kw's callers by flooring heat_price.derated_cops and
dhw_charge_kw -- reported to show what the fix would move."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path[:0] = ["tests/hastub", ".", "tests"]
import numpy as np
from custom_components.heatpump_optimizer import heat_price, thermal_model as tm
import golden

FIX = "--floorfix" in sys.argv
if FIX:
    _orig = heat_price.derated_cops
    heat_price.derated_cops = lambda c, p: [max(x, 1.0) for x in _orig(c, p)]

def run(d, price, setp):
    b = golden.make(weather_profile="winter_cold", price_profile=price,
                    config_overrides={"heat_pump_cop_partload_derate": d, "dhw_setpoint": setp})
    opt = b["optimizer"]; p = opt.model.params
    assert abs(p.cop_partload_derate - d) < 1e-12, p.cop_partload_derate
    r = opt.optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"],
        outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"],
        solar_radiation=b["solar"], start_time=golden.START))
    cops = heat_price.dhw_heat_cops(r, p, tm.partload_factor)
    dhw = np.asarray(r.dhw_power_schedule, float)
    sub = [(c, w) for c, w in zip(cops, dhw) if w > 1e-6]
    bad = [(c, w) for c, w in sub if c < 1.0 - 1e-12]
    scops = heat_price.space_heat_cops(r, p, tm.partload_factor)
    sbad = sum(1 for c, w in zip(scops, r.power_schedule) if w > 1e-6 and c < 1 - 1e-12)
    mn = min((c for c, _ in sub), default=float("nan"))
    print(f"RESULT solve[d{d},{price},set{setp}] dhw_steps={len(sub)} dhw_cop_lt1={len(bad)} "
          f"kwh_at_lt1={sum(w for _, w in bad)*0.25:.3f} min_dhw_cop={mn:.4f} space_cop_lt1={sbad} "
          f"max_dhw_draw={dhw.max():.3f}")
    return len(bad)

def direct(d):
    cfg = golden.house(heat_pump_cop_partload_derate=d)
    p = tm.ThermalParameters.from_config(cfg); m = tm.ThermalModel(p)
    st = p.dhw_store; T0 = 50.0; P = p.max_electrical_power; dt = 0.25
    heat = tm.dhw_charge_kw(m, 65.0, P, -16.0)  # COP at a 65 C store (floored band)
    if FIX: heat = max(heat, P)
    new, ref, inj, draw = tm.store_step(st, T0, heat, 0.0, st.ambient_c, dt)
    q = st.capacity_kwh_per_c * (new - T0) + (st.ua_kw_per_c * (T0 - st.ambient_c) + ref) * dt
    print(f"RESULT direct[d{d}] store_heat_per_kwh={q/(P*dt):.6f} (refused {ref:.3f} kW)")

tot = 0
for d in (0.0, 0.15, 0.30):
    direct(d)
    for price in ("winter_typical", "winter_extreme", "flat"):
        for setp in (55.0, 65.0):
            n = run(d, price, setp)
            if d > 0: tot += n
print(f"RESULT total_dhw_cop_lt1_steps(d>0)={tot}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
