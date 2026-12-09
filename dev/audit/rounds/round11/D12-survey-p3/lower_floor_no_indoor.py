#!/usr/bin/env python3
"""D12-p3: the two-zone lower-floor loss learner on an install with NO indoor sensor.

Metric (one line): lower_floor_loss_ratio (and _lower_floor_loss_samples = accepted Newton updates) after N
learner cycles, each one real HeatPumpOptimizerCoordinator._update_current_state() -- which runs
_async_learn_interval -> _close_fabric_interval -> _async_learn_lower_floor_loss (coordinator.py:5740) -- on a
plant whose TRUE lower-floor ratio is 1.0 (the model's own; every sensor reads a truth trajectory stepped by a
frozen copy of the coordinator's own ThermalModel, so a perfectly informed learner owes ratio == 1.000).
Count key: coord._lower_floor_loss_ratio / coord._lower_floor_loss_samples (production's own fields; the ratio is
published as data["lower_floor_loss_ratio"], coordinator.py:7751) and the replay's start upper temperature,
spied on coordinator._replay_step (unmodified, args recorded).
Slab: the replay's start slab is set to the truth's (an oracle slab sensor, all arms alike); not the axis.
Arms (two-zone, lower-floor sensor, outdoor -3, P kW commanded, plant at its steady state under P, 0.5 h cycles,
night, no wind/sun):
  indoor            indoor sensor reads the true upper floor          -> null control: ratio stays 1.000
  no_indoor         CONF_INDOOR_TEMP_ENTITY unset                     -> replay starts from upper=21.0 stand-in
  no_indoor_rooms   no indoor, CONF_ROOM_TEMPERATURE_ENTITIES reading the true upper floor (room-list axis)
  no_lower_sensor   no indoor, no CONF_LOWER_FLOOR_TEMP_ENTITY        -> config gate (coordinator.py:5768)
  indoor_no_lower   indoor sensor, no lower sensor                     -> config gate
Perturbation: --power P sets the true upper floor (1.15 kW -> ~19.0 C; 1.29 -> ~21.0; 1.43 -> ~23.0). The no_indoor
ratio moves away from 1.0 with the sign of 21.0 - true upper; at ~21.0 the stand-in happens to be right and
no_indoor matches the null; the indoor null stays at 1.000 throughout.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/lower_floor_no_indoor.py [--power 1.15] [--cycles 96] [--solve]
--solve: reach -- the published ratio and one real solve's planned kWh at the learned ratio vs ratio 1.0."""
import asyncio, copy, importlib.util, logging, os, sys
from dataclasses import replace
from datetime import timedelta
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
argv = sys.argv[1:]
def opt(n, d):
    return float(argv[argv.index(n) + 1]) if n in argv else d
P, N, SOLVE = opt("--power", 1.15), int(opt("--cycles", 96)), "--solve" in argv
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as c, coordinator as C
from heatpump_optimizer.thermal_model import ThermalState
logging.disable(logging.CRITICAL)

seen = []
_orig_step = C._replay_step
def spy(model, state, *a, **k):
    seen.append((state.upper_floor_temperature, state.room_temperature))
    return _orig_step(model, state, *a, **k)
C._replay_step = spy

OUT, DT = -3.0, 0.5
def arm(name, indoor, lower, rooms):
    cfg = {**S.GEN_BASE, "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
    cfg.pop(c.CONF_DHW_TANK_VOLUME); cfg.pop(c.CONF_DHW_TEMP_ENTITY)
    states = {"sensor.outdoor": S.T(OUT)}
    if not indoor:
        cfg.pop(c.CONF_INDOOR_TEMP_ENTITY)
    if lower:
        cfg[c.CONF_LOWER_FLOOR_TEMP_ENTITY] = "sensor.lower"
    if rooms:
        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
    hass, coord = S.build(cfg, states, entry_id=f"lfni_{name}")
    assert coord._ctx._thermal_params.two_zone_enabled
    truth_model = copy.deepcopy(coord._thermal_model)
    # The truth sits at the plant's own steady state under P (stationary: every interval is the same sample).
    truth = ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
                         slab_temperature=24.0, outdoor_temperature=OUT)
    for _ in range(3000):
        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=0.0, precipitation=0.0, solar_radiation=0.0,
                                          dt_hours=DT, hour_of_day=1.0)
    truth = replace(truth, room_temperature=truth.upper_floor_temperature)
    up0 = truth.upper_floor_temperature
    t = dt_util.now().replace(hour=1, minute=0, second=0, microsecond=0)
    seen.clear()
    prev = None
    for i in range(N):
        hass.states.set("sensor.outdoor", S.T(OUT))
        if indoor:
            hass.states.set("sensor.indoor", S.T(round(truth.upper_floor_temperature, 3)))
        if lower:
            hass.states.set("sensor.lower", S.T(round(truth.lower_floor_temperature, 3)))
        if rooms:
            for r, d in (("climate.r1", -0.1), ("climate.r2", 0.1)):
                hass.states.set(r, FakeState("heat", attributes={"current_temperature": round(truth.upper_floor_temperature + d, 3),
                                                                 "temperature": 21.0, "hvac_action": "heating"}))
        dt_util.freeze(t)
        # Oracle slab (every arm alike): the interval's start state carries the TRUE slab, as a slab sensor
        # would; the slab is not the axis, and without this the null control replays a seeded slab.
        if coord._last_house_sample is not None and prev is not None:
            coord._last_house_sample = replace(coord._last_house_sample, slab_temperature=prev.slab_temperature)
        coord._current_action = {"power": P}
        asyncio.run(coord._update_current_state())
        # truth advances one interval under the same commanded power, at the learner's own hour/weather
        prev = truth
        w = coord._current_weather()
        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=w[0], precipitation=w[1],
                                          solar_radiation=0.0, dt_hours=DT, hour_of_day=t.hour + t.minute / 60.0)
        truth = replace(truth, room_temperature=truth.upper_floor_temperature)
        t += timedelta(hours=DT)
    ratio, samples = coord._lower_floor_loss_ratio, coord._lower_floor_loss_samples
    model_u = coord._thermal_model._zone_loss(0.0, 0.0)[1]  # the lower-floor U the solve's model integrates with
    solve = ""
    if SOLVE and samples:
        # Reach: one real _async_update_data at the learned ratio, then again with the ratio at its default (1.0);
        # the clock is held, so no interval closes and no learner runs between the two.
        def plan():
            data = asyncio.run(coord._async_update_data())
            res = coord._optimization_result
            return (data or {}).get("lower_floor_loss_ratio"), round(sum(res.power_schedule) * coord._ctx._opt_config.dt_hours, 3)
        pub_l, kwh_l = plan()
        coord._apply_lower_floor_loss_ratio(1.0)
        pub_d, kwh_d = plan()
        coord._apply_lower_floor_loss_ratio(ratio)
        solve = f"\tpublished_ratio={pub_l}\tplan_kwh@learned={kwh_l}\tplan_kwh@ratio1={kwh_d} (published {pub_d})"
    dt_util.freeze(None)
    starts = sorted({round(u, 2) for u, _ in seen})
    print(f"CELL {name}\tratio={ratio:.4f}\tupdates={samples}\treplays={len(seen)}"
          f"\treplay_upper_start={starts[:3]}{'...' if len(starts) > 3 else ''}"
          f"\tmodel_room={coord._ctx._current_state.room_temperature:.2f}\ttrue_upper={up0:.2f}->{truth.upper_floor_temperature:.2f}\ttrue_lower={truth.lower_floor_temperature:.2f}"
          f"\thouse_scale={coord._house_heat_loss_scale:.4f}\tmodel_lower_U={model_u:.4f}{solve}")
    return ratio, samples, up0

res = {}
for name, ind, low, rooms in (("indoor", True, True, False), ("no_indoor", False, True, False),
                              ("no_indoor_rooms", False, True, True), ("no_lower_sensor", False, False, False),
                              ("indoor_no_lower", True, False, False)):
    res[name] = arm(name, ind, low, rooms)
for name, (r, s, up) in res.items():
    print(f"RESULT {name}_ratio={r:.4f} count (power={P} true_upper={up:.2f} cycles={N})")
    print(f"RESULT {name}_updates={s} count")
print(f"RESULT no_indoor_ratio_error_vs_null={res['no_indoor'][0] - res['indoor'][0]:+.4f} count")
