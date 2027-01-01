"""Quiet silent window; the pump, in silent mode now, reads a draw equal to the nameplate. Plan + published breach."""
import logging; logging.disable(50)
from datetime import datetime, timezone
from types import SimpleNamespace as NS
import numpy as np
from custom_components.heatpump_optimizer import const as c, plan_breach, quiet_windows as q
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from custom_components.heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, SolveInputs, SolveLimits, ForecastSeries
start = datetime(2026, 1, 15, 4, 0, tzinfo=timezone.utc)
def run(name, extra, states):
    cfg = {c.CONF_HEAT_PUMP_MAX_POWER: 5.0, c.CONF_HEAT_PUMP_MIN_POWER: 1.0, c.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00",
           c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.night", **extra}
    now = datetime.now(timezone.utc)
    st = {k: NS(entity_id=k, state=v, attributes=a, last_updated=now, last_changed=now, last_reported=now) for k, (v, a) in states.items()}
    p = ThermalParameters.from_config(cfg); n = 96
    quiet = q.compose_with_silent(None, cfg, st.get, start, n, 0.25, p.max_electrical_power)
    print(name, "measured", q.measured_ceiling_kw(cfg, st.get, 5.0), "caps", None if quiet.caps is None else sorted(set(quiet.caps)),
          "reasons", None if quiet.cap_reasons is None else sorted(set(quiet.cap_reasons)))
    for room in (18.5, 21.0):
        o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=20.0, max_temp=23.0))
        z = np.zeros(n)
        r = o.optimize(inputs=SolveInputs(state=ThermalState(room_temperature=room, slab_temperature=room + 1, outdoor_temperature=-10.0),
            forecast=ForecastSeries(prices=1.0 + 0.5 * np.sin(np.arange(n) / 15), outdoor_temps=np.full(n, -10.0), wind_speeds=z, precipitation=z, solar_radiation=z),
            start_time=start, limits=SolveLimits(power_caps_extra=quiet.caps, power_caps_reasons=quiet.cap_reasons, off_steps=quiet.off_steps, quiet_actions=quiet.actions)))
        b = plan_breach.breach_of({"mode": "auto", "predictive_info": r.predictive_info}, "space")
        print("  room", room, "breach", r.predictive_info.get("power_cap_breach_c"), b, "repair notice:", plan_breach.notice(b, "space"), "kWh", round(sum(r.power_schedule) / 4, 3))
on = {"switch.night": ("on", {})}
run("power meter 5.0 kW", {c.CONF_POWER_ENTITY: "sensor.hp_power"}, {**on, "sensor.hp_power": ("5.0", {"unit_of_measurement": "kW"})})
run("compressor number at its max", {c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz"}, {**on, "number.hz": ("80", {"min": 20, "max": 80, "unit_of_measurement": "Hz"})})
