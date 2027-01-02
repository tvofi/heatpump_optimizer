"""update_loop.py <tree> <policy> <true_scale> <true_emitters> [kind kw loss]: a house updated with a loss learned on the
pump's emitter figure. ``true_emitters``: first or rated. Policies: keep (samples as stored), open (1), fresh (scale 1).
TANK=0 folds without the tank's own balance, STEP is the probe's step, PROBE=0 a house without one. The plan is solved each 6 h on what is believed; the real house runs it; each dark quarter folds as production does."""
import os, sys
tree, policy, true_scale, true_em, *house = sys.argv[1:]
os.chdir(tree); sys.path[:0] = [os.path.join(tree, d) for d in ("tests", "tests/hastub", "custom_components")]
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from profiles import solve_inputs
from heatpump_optimizer import fabric_learning as fl
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.thermal_learning import replay_step
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
kind, kw, loss = (house or ["radiators", "5", "0.15"]); kw, loss = float(kw), float(loss)
p0 = ThermalParameters(mixing_valve_mode="manual", max_electrical_power=kw, cop_nominal=3.5, internal_gains=0.0, heat_loss_coefficient=loss, wind_sensitivity=0.0,
                       mixing_valve_target=21.0, lower_floor_emitter=kind, buffer_tank_volume=500.0, buffer_max_temp=float(os.environ.get("CAP", "55")), cop_flow_carnot=True)
real = ThermalModel(replace(p0, house_heat_loss_scale=float(true_scale), emitters_rated=true_em == "rated", **({} if true_em == "rated" else {"emitter_output": (("house", 1.0),)})))
out = lambda h: -4.0 - 4.0 * np.cos((h % 24 - 15) * np.pi / 12) * -1
price = lambda h: 1.0 + 0.5 * np.sin((h % 24) * np.pi / 12)


def days(believed, n_days, scale, samples, state):
    rows, kept = [], state.buffer_tank_temperature
    for day in range(n_days):
        kwh = cost = 0.0; rooms = []
        for part in range(4):
            t0 = 24 * day + 6 * part
            hours = t0 + np.arange(96) * 0.25
            params = replace(believed, house_heat_loss_scale=scale)
            opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=20.0, min_temp=18.0, max_temp=22.0))
            power = np.asarray(opt.optimize(inputs=solve_inputs(initial_state=state if PROBE else replace(state, buffer_tank_temperature=kept), prices=price(hours), outdoor_temps=out(hours),
                               start_time=datetime(2026, 1, 15, tzinfo=timezone.utc) + timedelta(hours=t0))).power_schedule)
            for i in range(24):
                h = float(hours[i]); o = float(out(h)); opening = replace(state, outdoor_temperature=o)
                # The valve holds the curve the plan believes in, the house answers with its own emitters.
                target = ThermalModel(params).flow_target_for_indoor(21.0, o)
                mine = ThermalModel(replace(real.params, mixing_valve_target=21.0 + target - real.flow_target_for_indoor(21.0, o)) if WRITTEN else real.params)
                state = mine.simulate_step(opening, float(power[i]), o, dt_hours=0.25)
                kwh += power[i] * 0.25; cost += power[i] * 0.25 * price(h); rooms.append(state.room_temperature)
                if not PROBE:  # the tank is the model's own, carried from quarter to quarter
                    opening = replace(opening, buffer_tank_temperature=kept)
                    kept = ThermalModel(params).simulate_step(opening, float(power[i]), o, dt_hours=0.25).buffer_tank_temperature
                if not 8 <= h % 24 < 16:
                    probe = [round(x.buffer_tank_temperature / STEP) * STEP if STEP else x.buffer_tank_temperature for x in (opening, state)]
                    seen = replay_step(ThermalModel(params), replace(opening, buffer_tank_temperature=probe[0]), float(power[i]), o, (0.0, 0.0), 0.25, 0.0, None,
                                       None, None, None, probe[1] if TANK and PROBE and not params.emitters_rated else None)
                    step = fl.fold_house_heat_loss(scale, params, state.room_temperature - seen.room_temperature, opening.room_temperature - o, 0.25, fl.loss_trust(samples, 0.25))
                    if step: scale, samples = float(np.clip(step[1], 0.3, 3.0)), samples + 1
        rows.append((round(float(kwh), 1), round(float(cost), 1), round(min(rooms), 1), round(max(rooms), 1), round(scale, 2)))
    return rows, scale, samples, state


WRITTEN = False
TANK, STEP, PROBE = os.environ.get("TANK", "1") == "1", float(os.environ.get("STEP", "0")), os.environ.get("PROBE", "1") == "1"
start = ThermalState(room_temperature=20.0, slab_temperature=21.0, buffer_tank_temperature=40.0, outdoor_temperature=-4.0)
before, scale, samples, state = days(replace(p0, emitters_rated=True), 0 if policy == "fresh" else 5, 1.0, 1, start)
print("before", before[-1:])
if policy == "open": samples = 1
if policy == "fresh": scale, samples = 1.0, 0
if policy == "before": print(days(replace(p0, emitters_rated=True), 5, scale, samples, state)[0])
else: print(policy, days(p0, 5, scale, samples, state)[0])
