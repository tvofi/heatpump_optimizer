"""Shared closed-loop driver for the m5est learner harnesses (not a harness itself).

Drives the REAL coordinator's house heat-loss and internal-gains learners
(``HeatPumpOptimizerCoordinator._async_learn_house_heat_loss`` over
``_close_fabric_interval``), exactly as ``tests/rolling.py:run_rolling(learn=True)``
does, but under a fixed weather-compensated power schedule instead of the
optimizer (so a run costs seconds), on a dark winter (solar 0, every interval
reaches the dark-only folds). The plant is a ThermalModel whose heat loss is
``plant_error`` x configured and whose internal gains are ``true_gains``.
The learner sees ``sense_room(true_room, t)`` and ``sense_out(true_out, t)`` and the
electrical power ``power_seen(p, t)``; the plant gets ``p``.
After each fold the learner's own published corrections
(``_model_corrections(now)['internal_gains_profile']``) are pushed into its model,
as the coordinator's state refresh does.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta

import numpy as np

from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.util import dt as dt_util
from profiles import DT, house, weather
from heatpump_optimizer.const import CONF_INDOOR_TEMP_ENTITY
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries

START = datetime(2026, 1, 15, 0, 0)


def run(days=10, plant_error=1.25, true_gains=0.3, cfg_over=None, sense_room=None, sense_out=None,
        power_seen=None, seed=0, weather_profile="winter_cold", gains_learning=True, swing=0.0):
    rng = np.random.default_rng(seed)
    cfg = house(dhw=False)
    cfg.update({"internal_gains_learning_enabled": gains_learning})
    cfg.update(cfg_over or {})
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = False
    model = ThermalModel(params)
    pp = ThermalParameters.from_config(cfg)
    pp.dhw_enabled = False
    pp.heat_loss_coefficient *= plant_error
    pp.upper_floor_heat_loss *= plant_error
    pp.lower_floor_heat_loss *= plant_error
    pp.internal_gains = true_gains
    pp.internal_gains_profile = None
    plant = ThermalModel(pp)
    opt_cfg = OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0,
                                 min_temp=17.0, max_temp=23.0)
    learner = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={**cfg, CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}))
    learner._thermal_params = params
    learner._thermal_model = model
    learner._opt_config = opt_cfg
    learner._optimizer = HeatPumpOptimizer(model, opt_cfg)
    steps = int(days * 24 / DT)
    outdoor, wind, rain, _solar = weather(weather_profile, START)
    n0 = len(outdoor)
    state = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(outdoor[0]),
                         upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
                         buffer_tank_temperature=40.0)
    ua_cfg = params.heat_loss_coefficient
    hist = {"scale": [], "samples": [], "room": [], "gains_mean": []}
    for k in range(steps):
        now = START + timedelta(hours=k * DT)
        # swing: an added multi-day outdoor swing (K amplitude, 9-day period) so UA and gains separate
        out = float(outdoor[k % n0]) + swing * float(np.sin(2 * np.pi * k * DT / 216.0))
        cop = model.compute_cop(out)
        # weather-compensated heat with a slow square excitation (+-25 %), electrical = heat / COP
        heat = max(ua_cfg * plant_error * (21.0 - out) - true_gains, 0.0) * (1.25 if (k // 16) % 2 else 0.75)
        p = float(np.clip(heat / max(cop, 1.0), params.min_electrical_power if hasattr(params, "min_electrical_power") else 0.0,
                          params.max_electrical_power))
        room, slab, upper, lower, *_ = plant.simulate_trajectory(
            initial_state=state, power_schedule=np.array([p]),
            weather=WeatherSeries(outdoor_temps=np.array([out]), wind_speeds=np.array([float(wind[k % n0])]),
                                  precipitation=np.array([float(rain[k % n0])]), solar_radiation=np.array([0.0])),
            dt_hours=DT)
        state = ThermalState(room_temperature=float(room[-1]), slab_temperature=float(slab[-1]),
                             outdoor_temperature=out, upper_floor_temperature=float(upper[-1]),
                             lower_floor_temperature=float(lower[-1]), dhw_temperature=50.0,
                             buffer_tank_temperature=40.0, solar_radiation=0.0)
        seen = ThermalState(
            room_temperature=float(sense_room(state.room_temperature, k * DT, rng) if sense_room else state.room_temperature),
            slab_temperature=state.slab_temperature,
            outdoor_temperature=float(sense_out(out, k * DT, rng) if sense_out else out),
            upper_floor_temperature=state.upper_floor_temperature, lower_floor_temperature=state.lower_floor_temperature,
            dhw_temperature=50.0, buffer_tank_temperature=40.0, solar_radiation=0.0)
        dt_util.freeze(now + timedelta(hours=DT))
        learner._current_state = seen
        learner._pipeline.hub.action = {"power": float(power_seen(p, k * DT) if power_seen else p), "dhw_power": 0.0}
        learner._weather_forecast = [{"wind_speed": float(wind[k % n0]), "precipitation": float(rain[k % n0])}]
        asyncio.run(learner._learned._async_learn_house(learner._learned._close_interval()))
        prof = learner._model_corrections(now)["internal_gains_profile"]
        learner._thermal_model.params.internal_gains_profile = prof
        hist["scale"].append(learner._learned.house_heat_loss_scale)
        hist["samples"].append(learner._learned.house_heat_loss_samples)
        hist["room"].append(state.room_temperature)
        hist["gains_mean"].append(float(np.mean(prof)) if prof is not None else float(params.internal_gains))
    dt_util.freeze(None)
    return {k: np.asarray(v) for k, v in hist.items()}, learner
