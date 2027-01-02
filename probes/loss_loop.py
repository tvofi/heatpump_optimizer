"""The house loss beside a scale that is put back: the real plan, the real learners (house loss, COP), one room sensor and a power meter, no heat reading.
The pump draws the power it is asked for (gain G on the meter) and delivers the true COP on it. v12.0.0 had left the scale at S0 and the loss at L0.
args: comma list of homes, each scale:loss:mean_outdoor:gain[:fix], days. 'fix' starts the loss over (1.0, no samples) at the instant the watch owes the configured scale.
One line a home: each day's scale, loss, lowest and highest room, kWh, cost, and the lower bound the person set."""
import asyncio, math, sys, time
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

NAME, H = pkg.__file__.split("/")[-4], 24
SPOT = np.array([0.5, 0.45, 0.4, 0.4, 0.45, 0.6, 1.1, 1.6, 1.8, 1.5, 1.2, 1.1, 1.0, 1.0, 1.1, 1.3, 1.7, 2.0, 1.9, 1.5, 1.1, 0.8, 0.7, 0.6])


def home(spec, days):
    parts = spec.split(":")
    s0, l0, mean, gain = (float(x) for x in parts[:4])
    fix, top = "fix" in parts, 6.0
    cfg = {**profiles.house(dhw=False, heat_pump_max_power=top, heat_pump_min_power=0.6), "dhw_enabled": False,
           "heat_pump_power_entity": "sensor.kw", "indoor_temp_entity": "sensor.indoor"}
    c = _t2_coord(**cfg)
    L, p = learners_of(c), c._thermal_params
    truth = ThermalModel(replace(p))
    L._apply_cop_scale(s0)
    L.cop_samples = 500
    L._apply_house_scale(l0)
    L.house_heat_loss_samples = 500
    rng, t0, real = np.random.default_rng(11), datetime(2027, 1, 5, tzinfo=timezone.utc), dt.now
    outside = lambda i: mean + 2.5 * np.sin((i % 48 / 2 - 9) / 24 * 2 * np.pi) + 1.5 * np.sin(i / 150)
    st = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=float(outside(0)), dhw_temperature=45.0)
    c._weather_forecast = [{"wind_speed": 0.0, "precipitation": 0.0}]
    c._current_state = bel = st
    cfgo = OptimizationConfig(horizon_hours=H, time_step_minutes=30)
    out, day, was, t1, cost, kwh, low, under = [], [], L.cop_scale, time.time(), 0.0, 0.0, 99.0, []
    for i in range(days * 48):
        prices = np.repeat(np.roll(SPOT, -((i // 2) % 24)), 2)
        if i % 2:
            prices = np.roll(prices, -1)
        outs = np.array([outside(i + k) for k in range(2 * H)])
        st = replace(st, outdoor_temperature=float(outs[0]))
        plan = HeatPumpOptimizer(c._thermal_model, cfgo).optimize(inputs=profiles.solve_inputs(
            initial_state=replace(bel, outdoor_temperature=float(outs[0])), prices=prices, outdoor_temps=outs, wind_speeds=np.zeros(2 * H), precipitation=np.zeros(2 * H),
            solar_radiation=np.zeros(2 * H), start_time=datetime(2027, 1, 5) + timedelta(minutes=30 * i)))
        ask = float(plan.power_schedule[0])
        prior = replace(bel, outdoor_temperature=float(outs[0]))
        c._current_state = prior
        st = truth.simulate_step(st, ask, outs[0], dt_hours=0.5)
        metered = gain * ask * (1 + 0.01 * rng.standard_normal())
        bel = replace(bel, room_temperature=st.room_temperature, outdoor_temperature=float(outside(i + 1)), buffer_tank_temperature=st.buffer_tank_temperature)
        c._current_state = bel
        c._current_action, c._measured_power = {"power": ask, "dhw_power": 0.0}, metered
        now = t0 + timedelta(minutes=30 * (i + 1))
        dt.now = lambda now=now: now
        try:
            dr.fold(c._accuracy.draw, metered, (ask, 0.0), p, frozen=False, distorted=False, defrost=False)
            carried = asyncio.run(L.async_learn(prior, slab_unsensed=True))
            bel = replace(bel, **{k: v for k, v in carried.items() if hasattr(bel, k)})
            c._current_state = bel
        finally:
            dt.now = real
        if fix and abs(math.log(L.cop_scale / was)) > 0.06 and abs(L.cop_scale - 1.0) < 1e-9:
            L._apply_house_scale(1.0)
            L.house_heat_loss_samples = 0
        was = L.cop_scale
        day.append((st.room_temperature, ask * 0.5, ask * 0.5 * prices[0]))
        if i % 48 == 47:
            r = [d[0] for d in day]
            out.append(f"{L.cop_scale:.2f}/{L.house_heat_loss_scale:.2f} {min(r):.1f}-{max(r):.1f}")
            day = []
        cost += ask * 0.5 * float(prices[0])
        kwh += ask * 0.5
        low = min(low, st.room_temperature)
        hour = (i % 48) / 2
        under.append((max(0.0, cfgo.get_temp_bounds(hour)[0] - st.room_temperature) * 0.5, i // 48))
    print(NAME, spec, f"comfort {cfgo.comfort_temp_day} day {cfgo.comfort_temp_night} night, floor {cfgo.min_temp} day {cfgo.min_temp - cfgo.night_min_offset} night: scale/loss room low-high by day", "; ".join(out),
          f"| lowest {low:.2f}, under the floor {sum(u for u, _ in under):.1f} K h in {sum(u > 0 for u, _ in under) / 2:.1f} h, by day {[round(sum(u for u, k in under if k == d), 1) for d in range(days)]}; {kwh:.0f} kWh, cost {cost:.0f}, loss folds {L.house_heat_loss_samples}, cop folds {L.cop_samples}, {time.time() - t1:.0f} s", flush=True)


for spec in sys.argv[1].split(","):
    home(spec, int(sys.argv[2]))
