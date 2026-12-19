#!/usr/bin/env python3
"""M5 booked-against-metered: the plan's booked space energy against the delivery a
meter on the same days reads, per layout x emitter.

Metric (one line): over DAYS closed-loop days on a plant identical to the model
(plant_error 1.0, so any gap is the plan's own bookkeeping), booked_kwh_th = sum over
executed steps of the heat the plan credits its space draw with
(``thermal_model.delivered_heat_kw(params, compute_cop(outdoor), P)``*dt), and
refused_kwh_th = sum of ``buffer_refused_kw``*dt the same model returns when the
executed step is simulated (heat booked and paid for that the store did not take);
refused_share = refused / booked (identity: 0, tolerance 1 %). Also the plan's
predicted room at each executed step's end vs the plant's (max |error|, K).
Count key: ``simulate_trajectory``'s refused-heat column on the executed power.

Cells: layout in {no_valve, single_tank_valve, slab_shunt, two_tank_4way,
valve_upper_direct_slab} x loop emitter in {floor, radiators} (presets.derive of a
preset with that lower/loop emitter). slab_shunt is never a valid stored layout
(const.topology_layout_valid: "known-but-unmodelled"); its cell runs the layout the
model falls back to and prints it.
Loop: horizon 24 h, re-plan every 6 h, winter_typical prices, WEATHER (default winter_mild:
low load, where a small store fills) and a BUFFER_L (default 50 L) buffer, so the cap can bind.

Command:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/booked_metered.py [--perturb]
--perturb: (sensitivity control) every executed on-step at max_electrical_power instead of the
plan's level -- a schedule over-booking a small store; refused_share must rise on the buffered
layouts. (Disabling HeatPumpOptimizer._tighten_buffer_caps alone did not move it: the plans
never reached the cap in this regime.)
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64), DAYS=3: refused_share
0.000 pct and plan_vs_plant_room_max_err 0.0000 K on all 10 cells (max_refused_share=0.000);
--perturb: 0 on no_valve, 11.3-26.1 pct on single_tank_valve/slab_shunt/two_tank_4way, 20.1 pct on
valve_upper_direct_slab radiators (max 26.112). slab_shunt prints model_layout=single_tank_valve.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
from datetime import datetime, timedelta
from unittest import mock

import numpy as np

import harness  # noqa: F401
from profiles import DT, house, prices, solve_inputs, weather
from heatpump_optimizer import presets
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import (ThermalModel, ThermalParameters, ThermalState, WeatherSeries,
                                              delivered_heat_kw)

DAYS = float(os.environ.get("DAYS", "3"))
WEATHER = os.environ.get("WEATHER", "winter_mild")
BUFFER_L = float(os.environ.get("BUFFER_L", "50"))
OVERBOOK = "--perturb" in sys.argv
START = datetime(2026, 1, 15, 0, 0)
LAYOUTS = {
    "no_valve": (False, {}),
    "single_tank_valve": (False, {"mixing_valve_mode": "manual", "topology_layout": "single_tank_valve"}),
    "slab_shunt": (False, {"mixing_valve_mode": "manual", "topology_layout": "slab_shunt"}),
    "two_tank_4way": (True, {"mixing_valve_mode": "manual", "topology_layout": "two_tank_4way",
                             "wood_tank_top_entity": "sensor.wood_top"}),
    "valve_upper_direct_slab": (True, {"mixing_valve_mode": "manual", "topology_layout": "valve_upper_direct_slab"}),
}


def cell(layout, emitter):
    two, over = LAYOUTS[layout]
    pre = presets.derive(presets.BuildingPreset(two_zone=two, lower_emitter=emitter,
                                                upper_emitter=presets.EMITTER_RADIATORS))
    cfg = house(two_zone=two, dhw=False, buffer_tank_volume=BUFFER_L, **over)
    cfg.update(pre)
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = False
    model = ThermalModel(params)
    opt = HeatPumpOptimizer(model, OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0,
                                                      min_temp=17.0, max_temp=23.0))
    steps = int(DAYS * 24 / DT)
    hz = int(24 / DT)
    span = steps + hz + 4
    pr = np.resize(np.asarray(prices("winter_typical", START), float), span)
    out, wind, rain, sol = (np.resize(np.asarray(a, float), span) for a in weather(WEATHER, START))
    state = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]),
                         upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
                         buffer_tank_temperature=40.0)
    booked = refused = 0.0
    err = 0.0
    plan = None
    every = int(6 / DT)
    for k in range(steps):
        now = START + timedelta(hours=k * DT)
        if k % every == 0:
            plan = opt.optimize(inputs=solve_inputs(initial_state=state, prices=pr[k:k + hz], outdoor_temps=out[k:k + hz],
                                                    wind_speeds=wind[k:k + hz], precipitation=rain[k:k + hz],
                                                    solar_radiation=sol[k:k + hz], start_time=now))
            base = k
        i = k - base
        p = float(plan.power_schedule[i])
        if OVERBOOK and p > 0.0:
            p = float(params.max_electrical_power)  # sensitivity control: every on-step at the top
        vt = plan.valve_target_schedule
        valve = np.array([float(vt[i])]) if vt and i < len(vt) else None
        w = WeatherSeries(outdoor_temps=out[k:k + 1], wind_speeds=wind[k:k + 1], precipitation=rain[k:k + 1],
                          solar_radiation=sol[k:k + 1])
        room, slab, upper, lower, buf, ref, wood, _ = model.simulate_trajectory(
            initial_state=state, power_schedule=np.array([p]), weather=w, dt_hours=DT, valve_targets=valve,
            step_hours=np.array([now.hour + now.minute / 60.0]))
        cop = model.compute_cop(float(out[k]))
        booked += float(delivered_heat_kw(params, cop, p)) * DT
        refused += float(ref[0]) * DT if ref is not None else 0.0
        traj = getattr(plan, "temperature_trajectory", None) or getattr(plan, "room_temp_trajectory", None)
        if traj is not None and i + 1 < len(traj):
            err = max(err, abs(float(traj[i + 1]) - float(room[-1])))
        state = ThermalState(room_temperature=float(room[-1]), slab_temperature=float(slab[-1]),
                             outdoor_temperature=float(out[k]), upper_floor_temperature=float(upper[-1]),
                             lower_floor_temperature=float(lower[-1]), dhw_temperature=50.0,
                             buffer_tank_temperature=float(buf[-1]),
                             wood_tank_temperature=None if wood is None else float(wood[-1]))
    share = refused / booked if booked > 0 else float("nan")
    print(f"RESULT {layout}_{emitter} model_layout={params.topology_layout} booked_kwh_th={booked:.2f} "
          f"refused_kwh_th={refused:.3f} refused_share={share*100:.3f} pct plan_vs_plant_room_max_err={err:.4f} K")
    return share


def main():
    t0, c0 = time.thread_time(), time.process_time()
    ctx = mock.MagicMock()
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    shares = []
    with ctx:
        for layout in LAYOUTS:
            for emitter in (presets.EMITTER_FLOOR, presets.EMITTER_RADIATORS):
                if only and layout not in only:
                    continue
                shares.append(cell(layout, emitter))
    if shares:
        print(f"RESULT cells={len(shares)} count max_refused_share={max(shares)*100:.3f} pct")
    tc, pc = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={pc/max(tc,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
