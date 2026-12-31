"""Refused heat of published combi-store plans. Run from the tree root: PYTHONPATH=tests/hastub:tests:custom_components python refused_probe.py"""
import sys, os
from datetime import datetime
from unittest import mock
import numpy as np
sys.path[:0] = [os.path.abspath(p) for p in ("tests/hastub", "tests", "custom_components")]
import harness  # noqa
from heatpump_optimizer import optimizer as om
from heatpump_optimizer.optimizer import ForecastSeries, HeatPumpOptimizer, OptimizationConfig, SolveInputs, WeatherSeries
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

SETUP = {"mixing_valve_mode": "smart_write", "cop_flow_carnot": True, "one_store": True, "dhw_effectiveness": 0.85,
         "combi_potable_volume_l": 40.0, "buffer_tank_volume": 270.0, "dhw_tank_volume": 270.0}
CHEAP = np.where(np.arange(96) < 32, 0.4, 2.2)


def run(name, limit, dhw_min, outdoor, prices, tank, hours_since=48.0, force_kw=None, **over):
    params = ThermalParameters(**{
        "dhw_enabled": True, "dhw_min_temp": dhw_min, "dhw_setpoint": limit, "dhw_windows": [(6.0, 9.0), (17.0, 22.0)],
        "dhw_daily_consumption": 150.0, "max_electrical_power": 6.0, "heat_loss_coefficient": 0.2, **SETUP, **over})
    model, cfg = ThermalModel(params), OptimizationConfig()
    state = ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=tank, buffer_tank_temperature=tank,
                         outdoor_temperature=outdoor, dhw_hours_since_legionella=hours_since)
    seen = []
    repair = HeatPumpOptimizer._repair_throttled_buffer_caps
    tighten = HeatPumpOptimizer._tighten_buffer_caps

    def spy(self, *a, **k):
        got = tighten(self, *a, **k)
        ref = k.get("_refused")
        seen.append((om._refused_kwh(ref[2], a[4]) if ref else None, got))
        return got
    opt = HeatPumpOptimizer(model, cfg)
    with mock.patch.object(HeatPumpOptimizer, "_tighten_buffer_caps", spy):
        r = opt.optimize(inputs=SolveInputs(state=state, forecast=ForecastSeries(
            prices=prices, outdoor_temps=np.full(96, outdoor), wind_speeds=np.zeros(96),
            precipitation=np.zeros(96), solar_radiation=np.zeros(96)), start_time=datetime(2026, 1, 15, 6, 0)))
    dt = cfg.dt_hours
    if force_kw is not None:  # instrument check: overwrite the published space plan before the replay
        r.power_schedule = np.full(96, force_kw)
    weather = WeatherSeries(outdoor_temps=np.full(96, outdoor), wind_speeds=np.zeros(96),
                            precipitation=np.zeros(96), solar_radiation=np.zeros(96))
    valves = getattr(r, "valve_target_schedule", None)
    valves = None if valves is None or len(valves) == 0 else np.asarray(valves, dtype=float)
    _, _, ref = om._refused_heat(opt, weather, state, r, dt, valves, None)
    below = model._last_store_below_refused
    ref = np.zeros(96) if ref is None else np.asarray(ref, dtype=float)
    below = np.zeros(96) if below is None else np.asarray(below, dtype=float).ravel()
    el = (np.sum(r.power_schedule) + np.sum(r.dhw_power_schedule)) * dt
    print(f"{name}\n  status={r.status} one_store={params.one_store} charge_below={params.dhw_charge_below:.2f} "
          f"store_max={params.buffer_max_temp:.0f}C dhw_setpoint={params.dhw_setpoint:.0f}C valve_schedule={'none' if valves is None else 'yes'}\n"
          f"  electric kWh total={el:.3f} (space {np.sum(r.power_schedule)*dt:.3f}, hot water {np.sum(r.dhw_power_schedule)*dt:.3f})\n"
          f"  buffer max={max(r.buffer_temp_trajectory):.2f}C hot-water tank max={max(r.dhw_temp_trajectory):.2f}C\n"
          f"  refused, 6th output: {om._refused_kwh(ref, dt):.3f} kWh thermal, step max {max(ref.max(), 0):.3f} kW ({max(ref.max(), 0)*dt:.3f} kWh), steps {int((ref > 1e-9).sum())}\n"
          f"  refused, hot-water charge into buffer: {om._refused_kwh(below, dt):.3f} kWh, step max {max(below.max(), 0):.3f} kW\n"
          f"  cap-repair checks (refused kWh, caps lowered): {[(None if a is None else round(a, 3), b) for a, b in seen]}")


for extra, tag in (({}, "charge share 0"), ({"dhw_charge_below": 0.7, "combi_read_lower_probe": False}, "charge share 0.7")):
    print(f"\n== combi store, {tag}")
    run("cold day -15 C, cheap night, limit 45, tank 40", 45.0, 33.0, -15.0, CHEAP, 40.0, **extra)
    run("cold day, small radiators (design dT 45), limit 45, tank 40", 45.0, 33.0, -15.0, CHEAP, 40.0, emitter_design_delta_t=45.0, **extra)
    run("mild day +8 C, cheap night, limit 55, tank 45", 55.0, 40.0, 8.0, CHEAP, 45.0, **extra)
    run("cheap night 0 C, limit 55, tank 45 (b4e06326c7 _lim_refused)", 55.0, 40.0, 0.0, CHEAP, 45.0, **extra)
    run("cheap night 0 C, limit 55, full store: tank 55", 55.0, 40.0, 0.0, CHEAP, 55.0, **extra)
    run("cheap night 0 C, limit 55, full store: tank 70", 55.0, 40.0, 0.0, CHEAP, 70.0, **extra)
print("\n== control: not a combi store")
run("cheap night 0 C, separate tanks, tank 45", 55.0, 40.0, 0.0, CHEAP, 45.0, one_store=False, dhw_effectiveness=1.0)

print("\n== disinfection cycle due, 10 C outdoors, flat price (space heat after the cycle)")
run("combi, legionella on, due, tank 40", 55.0, 45.0, 10.0, np.full(96, 1.0), 40.0, hours_since=1000.0, dhw_legionella_enabled=True, dhw_combi_legionella_force=True)
print("\n== instrument check: published space plan replaced by 6 kW every step (kWh lines below are then the forced plan's)")
run("combi, 0 C, tank 70, forced", 55.0, 40.0, 0.0, CHEAP, 70.0, force_kw=6.0)
