"""P15: a whole house, heating and hot water together, the real plan in the loop. Each half hour the optimizer plans both on the learned scale; the
pump delivers the heat the plan priced (so the house follows the plan's own trajectory) and draws what that heat costs it at its true efficiency.
args: true scale of heating, true scale of hot water (or own<kW>: the pump makes hot water at that power whatever is asked), mean outdoor, days,
pump maximum kW, tank litres, sd of the draw (0.01: the meter alone), seed"""
import sys, time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
import homeassistant.util.dt as dt
import profiles
from plants import _t2_coord
from harness import learners_of
from heatpump_optimizer import draw_range as dr
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalState
import heatpump_optimizer as pkg

a = sys.argv[1:]
true_space, hot_kind, mean, days, top, volume, sd, seed = float(a[0]), a[1], float(a[2]), int(a[3]), float(a[4]), float(a[5]), float(a[6]), int(a[7])
own = float(hot_kind[3:]) if hot_kind.startswith("own") else None
true_hot = None if own is not None else float(hot_kind)
H = 24


def at(plan, name, old):
    got = getattr(plan, name, None)
    return float(got[1]) if got is not None and len(got) > 1 else old


spot = np.array([0.5, 0.45, 0.4, 0.4, 0.45, 0.6, 1.1, 1.6, 1.8, 1.5, 1.2, 1.1, 1.0, 1.0, 1.1, 1.3, 1.7, 2.0, 1.9, 1.5, 1.1, 0.8, 0.7, 0.6])
c = _t2_coord(**{**profiles.house(dhw=True, heat_pump_max_power=top, heat_pump_min_power=min(1.0, top / 3), dhw_tank_volume=volume),
                 "dhw_enabled": True, "heat_pump_power_entity": "sensor.kw"})
L, p, rng, t0 = learners_of(c), c._thermal_params, np.random.default_rng(seed), datetime(2027, 1, 5, tzinfo=timezone.utc)
outside = lambda i: mean + 2.5 * np.sin((i % 48 / 2 - 9) / 24 * 2 * np.pi) + 2.0 * np.sin(i / 150)
state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=float(outside(0)), dhw_temperature=50.0)
real, marks, firsts, kinds, began, why = dt.now, [], {}, {"space": 0, "hot": 0, "both": 0, "none": 0}, time.time(), {}
for i in range(days * 48):
    prices = np.repeat(np.roll(spot, -((i // 2) % 24)), 2)
    outs = np.array([outside(i + k) for k in range(2 * H)])
    state = replace(state, outdoor_temperature=float(outs[0]))
    plan = HeatPumpOptimizer(c._thermal_model, OptimizationConfig(horizon_hours=H, time_step_minutes=30)).optimize(
        inputs=profiles.solve_inputs(initial_state=state, prices=prices, outdoor_temps=outs, wind_speeds=np.zeros(2 * H), precipitation=np.zeros(2 * H),
                                     solar_radiation=np.zeros(2 * H), start_time=datetime(2027, 1, 5) + timedelta(minutes=30 * i)))
    space, hot = float(plan.power_schedule[0]), float(plan.dhw_power_schedule[0])
    draw = space * L.cop_scale / true_space
    draw += 0.0 if hot <= 0.05 else own if own is not None else hot * L.cop_scale / true_hot
    metered = min(draw, top) * (1 + sd * rng.standard_normal()) if space + hot > 0.05 else 0.03
    kinds["both" if space > 0.05 and hot > 0.05 else "space" if space > 0.05 else "hot" if hot > 0.05 else "none"] += 1
    c._current_state = replace(state)
    c._current_action, c._measured_power = {"power": space, "dhw_power": hot}, max(metered, 0.0)
    dt.now = lambda now=t0 + timedelta(minutes=30 * i): now
    dr.fold(c._accuracy.draw, max(metered, 0.0), (space, hot), p, frozen=False, distorted=False, defrost=False)
    L._learn_cop(c._accuracy.draw)
    dt.now = real
    state = replace(state, dhw_temperature=float(plan.dhw_temp_trajectory[1]), room_temperature=float(plan.room_temp_trajectory[1]),
                    slab_temperature=at(plan, "slab_temp_trajectory", state.slab_temperature),
                    buffer_tank_temperature=at(plan, "buffer_temp_trajectory", state.buffer_tank_temperature))
    why[L.measured_cop.refusal] = why.get(L.measured_cop.refusal, 0) + 1
    asks = getattr(L.measured_cop, "asks", None)
    for name, probe in (("heating", asks.space), ("hot water", asks.hot_water)) if asks is not None else (("one", L.measured_cop.probe),):
        if probe.response != "pending" and name not in firsts:
            firsts[name] = round(i / 48, 1), probe.response
    if i % 48 == 47:
        marks.append(round(L.cop_scale, 3))
        print("day", (i + 1) // 48, marks[-1], firsts, kinds, f"folds {L.cop_samples}", f"{time.time() - began:.0f} s", file=sys.stderr, flush=True)
print(pkg.__file__.split("/")[-4], a, f"steps {kinds}; scale each day {marks}; first verdicts {firsts}; folds {L.cop_samples}; refusals {why}; "
      f"window {dr.ask_evidence(c._accuracy.draw)}; {time.time() - began:.0f} s", flush=True)
