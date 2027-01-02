#!/usr/bin/env python3
"""Ported (#4653) from the finder's refs/heads/r12pre/find/D2-k2:harnesses/m2_capacity_solve.py
(sha1 4e99488cf1cde04651cf09b1055837c13e9480f7): the stub's live state carries the tank the
evidence ran at, which the fixed ``ThermalLearning._fold_capacity`` reads as the interval's flow.
The tankcop arm is the finder's fix shape for the pre-fix caps, not meaningful on the fixed tree.

D2 M2 capacity-envelope, end to end: what the learned cap costs a solved plan in comfort.

Metric (one line): degree-steps (K x 15-min step) the solved plan's room trajectory
(``ThermalModel.simulate_trajectory`` on ``HeatPumpOptimizer.optimize``'s power schedule)
spends below the comfort floor, with ``power_caps_extra`` = the production
``HeatPumpOptimizerCoordinator._capacity_caps`` over an envelope learned through the
production ``_fold_capacity`` from the unit's own nameplate heat (arm ``cap``),
against no cap (arm ``nocap``) and against the cap priced at the tank flow the evidence
was delivered at (arm ``tankcop``, the fix's shape, in memory).
Count key: the room trajectory the plan's own power schedule produces.

Command (from the export root):
    PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r12_capacity_envelope_solve.py [--climate=NAME ...]
Null control: plant=direct (no valve) -> cap and nocap arms agree (no comfort cost).
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (tolerance 0.5 degree-steps on
the solver's own float noise): winter_cold valve ua0.3 tlearn55 cap 43.412 / nocap 1.440 /
tankcop 1.408; tlearn45 13.301 / 1.638 / 1.477; winter_mild valve ua0.6 tlearn55 104.231 /
15.434 / 15.439; direct rows cap - nocap within 0.12 (winter_cold ua0.3 2.454 vs 2.466).
Machine: shared Linux sandbox; numbers are solver outputs, not timings.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
from datetime import datetime
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = ["custom_components", "tests", "tests/hastub", "."]

import numpy as np  # noqa: E402

from heatpump_optimizer import coordinator as coord  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel, ThermalParameters, ThermalState, WeatherSeries, heat_per_cop_kw)
from profiles import house, prices, weather, solve_inputs, DT  # noqa: E402
from heatpump_optimizer.thermal_learning import ThermalLearning  # noqa: E402

START = datetime(2026, 1, 15)
Coord = coord.HeatPumpOptimizerCoordinator
FLOOR = 17.0


def build(plant, ua):
    cfg = dict(house(), mixing_valve_mode="manual" if plant == "valve" else "none", buffer_tank_volume=200.0)
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = False
    p.heat_loss_coefficient = ua
    return p, cfg


def learn_caps(p, t_out, t_learn, tankcop):
    model = ThermalModel(p)
    ctx = SimpleNamespace(_config=SimpleNamespace(capacity_curve_enabled=True), _thermal_params=p,
                          _current_state=SimpleNamespace(outdoor_temperature=0.0,
                                                         buffer_tank_temperature=40.0 if t_learn is None else t_learn))
    s = SimpleNamespace(_ctx=ctx, _capacity_envelope={}, _measured_power=p.max_electrical_power,
                        _thermal_model=model)
    s._commanded_power = lambda: p.max_electrical_power
    learned = s._learned = ThermalLearning.__new__(ThermalLearning)
    learned.capacity_envelope = s._capacity_envelope
    learned._ports = SimpleNamespace(
        config=lambda: ctx._config, params=lambda: ctx._thermal_params, state=lambda: ctx._current_state,
        measured_power=lambda: s._measured_power, commanded_power=lambda: s._commanded_power(),
        model=lambda: s._thermal_model)
    flow = t_learn if p.cop_flow_carnot else None
    for out in t_out:
        ctx._current_state.outdoor_temperature = float(out)
        heat = model.compute_cop(float(out), flow_temp=flow) * heat_per_cop_kw(p, p.max_electrical_power)
        learned._fold_capacity(heat / p.max_electrical_power, heat)
    patches = []
    if tankcop and flow is not None:
        orig = ThermalModel.compute_cop

        def cop(self, o, humidity=None, flow_temp=None):
            if sys._getframe(1).f_code.co_name == "_capacity_caps" and flow_temp is None:
                flow_temp = flow
            return orig(self, o, humidity, flow_temp)
        patches.append(mock.patch.object(ThermalModel, "compute_cop", cop))
    for x in patches:
        x.start()
    try:
        caps = Coord._capacity_caps(s, np.asarray(t_out), None, ThermalModel(p), None)
    finally:
        for x in patches:
            x.stop()
    return caps


def solve(p, caps, climate, t_buf0):
    m = ThermalModel(p)
    opt = HeatPumpOptimizer(m, OptimizationConfig(horizon_hours=24, time_step_minutes=15,
                                                  target_temp=21.0, min_temp=FLOOR, max_temp=23.0))
    pr = prices("winter_typical", START)
    ot, wi, ra, so = weather(climate, START)
    st = ThermalState(room_temperature=20.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]),
                      upper_floor_temperature=20.0, lower_floor_temperature=20.0,
                      buffer_tank_temperature=t_buf0)
    r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi,
                                         precipitation=ra, solar_radiation=so, start_time=START,
                                         power_caps_extra=caps))
    pw = np.asarray(r.power_schedule, dtype=float)
    room = m.simulate_trajectory(st, pw, WeatherSeries(outdoor_temps=ot, wind_speeds=wi, precipitation=ra,
                                                       solar_radiation=so), dt_hours=DT)[0][1:]
    return float(np.maximum(0.0, FLOOR - room).sum()), float(room.min()), float(pw.max())


def main():
    climates = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--climate=")] or [
        "winter_cold", "winter_mild", "shoulder"]
    cpu0, th0 = time.process_time(), time.thread_time()
    for climate in climates:
        ot = np.asarray(weather(climate, START)[0], dtype=float)
        for plant in ("valve", "direct"):
            for ua in (0.30, 0.45, 0.60):
                for t_learn in ((45.0, 55.0) if plant == "valve" else (None,)):
                    p, _ = build(plant, ua)
                    row = {}
                    for arm in ("cap", "nocap", "tankcop"):
                        if arm == "tankcop" and plant == "direct":
                            continue
                        caps = None if arm == "nocap" else learn_caps(p, ot, t_learn, arm == "tankcop")
                        viol, rmin, pwmax = solve(p, caps, climate, t_learn or 40.0)
                        cmin = float(np.min(caps)) if caps is not None else p.max_electrical_power
                        row[arm] = viol
                        print(f"RESULT {climate}.{plant}.ua{ua}.tlearn{t_learn}.{arm}.below_floor={viol:.3f} "
                              f"degree-steps (room_min={rmin:.2f} C, plan_max={pwmax:.2f} kW, cap_min={cmin:.2f} kW)")
    cpu, th = time.process_time() - cpu0, time.thread_time() - th0
    print(f"RESULT thread_factor={cpu / max(th, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = next(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin "))
    except Exception:
        sw = -1
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
