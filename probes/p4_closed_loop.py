"""P4: the same question with the real plan in the loop. Each half hour the optimizer plans on the learned scale, the pump
delivers the heat the plan priced (heat-led) up to its own maximum, the true model moves the house, the real learner folds the interval.
args: true scale, scale learned before, mean outdoor, days, plant (heat|power), configured max kW, 'ceiling' (a full-power ask is a
ceiling command: the pump gives its maximum whatever the plan believes) or 'free', prices (spot|flat)"""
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
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState
import heatpump_optimizer as pkg

true, start, mean, days, plant, top, ceiling, tariff = (float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]),
                                                        sys.argv[5], float(sys.argv[6]), sys.argv[7] == "ceiling", sys.argv[8])
H = 24
spot = np.array([0.5, 0.45, 0.4, 0.4, 0.45, 0.6, 1.1, 1.6, 1.8, 1.5, 1.2, 1.1, 1.0, 1.0, 1.1, 1.3, 1.7, 2.0, 1.9, 1.5, 1.1, 0.8, 0.7, 0.6])
c = _t2_coord(**{**profiles.house(dhw=False, heat_pump_max_power=top, heat_pump_min_power=0.6), "dhw_enabled": False, "heat_pump_power_entity": "sensor.kw"})
L = learners_of(c)
p = c._thermal_params
truth = ThermalModel(replace(p, cop_scale=true))
L._apply_cop_scale(start)
rng = np.random.default_rng(4)
t0 = datetime(2027, 1, 5, tzinfo=timezone.utc)
outside = lambda i: mean + 2.5 * np.sin((i % 48 / 2 - 9) / 24 * 2 * np.pi) + 2.0 * np.sin(i / 150)
state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=float(outside(0)))
real, marks, first, at_max, on, seen, began = dt.now, [], None, 0, 0, {}, time.time()
for i in range(days * 48):
    prices = np.repeat(np.roll(spot, -((i // 2) % 24)) if tariff == "spot" else np.ones(H), 2)
    outs = np.array([outside(i + k) for k in range(2 * H)])
    state = replace(state, outdoor_temperature=float(outs[0]))
    plan = HeatPumpOptimizer(c._thermal_model, OptimizationConfig(horizon_hours=H, time_step_minutes=30)).optimize(
        inputs=profiles.solve_inputs(initial_state=state, prices=prices, outdoor_temps=outs, wind_speeds=np.zeros(2 * H),
                                     precipitation=np.zeros(2 * H), solar_radiation=np.zeros(2 * H), start_time=datetime(2027, 1, 5) + timedelta(minutes=30 * i)))
    ask = float(plan.power_schedule[0])
    if plant == "heat":
        draw = ask * c._thermal_model.compute_cop(outs[0]) / truth.compute_cop(outs[0])
        draw = top if ceiling and ask >= 0.98 * top else min(draw, top)
    else:
        draw = ask
    state = truth.simulate_step(state, draw, outs[0], dt_hours=0.5)
    metered = draw * (1 + 0.01 * rng.standard_normal())
    on += ask > 0.3
    at_max += ask >= 0.98 * top
    c._current_state = replace(state, outdoor_temperature=float(outs[0]))
    c._current_action, c._measured_power = {"power": ask, "dhw_power": 0.0}, metered
    dt.now = lambda now=t0 + timedelta(minutes=30 * i): now
    dr.fold(c._accuracy.draw, metered, (ask, 0.0), p, frozen=False, distorted=False, defrost=False)
    L._learn_cop(c._accuracy.draw)
    dt.now = real
    e = dr.ask_evidence(c._accuracy.draw)
    seen[e] = seen.get(e, 0) + 1
    if first is None and L.measured_cop.scale_response != "pending":
        first = round(i / 48, 1), L.measured_cop.scale_response
    if i % 48 == 47:
        marks.append(round(L.cop_scale, 3))
        print("day", (i + 1) // 48, marks[-1], L.measured_cop.scale_response, e, f"at max {at_max / max(on, 1):.2f}", f"{time.time() - began:.0f} s", file=sys.stderr, flush=True)
print(pkg.__file__.split("/")[-4], sys.argv[1:], f"running {on} of {days * 48}, at the maximum {at_max / max(on, 1):.2f}; scale each day {marks}; first verdict {first}; at the end {L.measured_cop.scale_response}; "
      f"cycles by evidence {seen}; samples {L.cop_samples}; room {state.room_temperature:.1f}; {time.time() - began:.0f} s", flush=True)
