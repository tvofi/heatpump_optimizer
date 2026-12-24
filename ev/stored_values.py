"""What the integration does with stored values the new service ranges refuse. Run from a repository root."""
import sys, inspect
sys.path[:0] = ["tests/hastub", "custom_components", "tests", "."]
import numpy as np
from heatpump_optimizer import comfort_band, flow_lift, optimizer, quiet_windows, silent_mode, tariff, thermal_model as tm
from heatpump_optimizer.entry_config import EntryConfig

print("fraction 0.4: stored read", EntryConfig.from_mapping({"silent_mode_power_fraction": 0.4}).silent_mode_power_fraction)
for f in (0.4, 0.6, 0.8):
    name = next(n for n, fn in vars(quiet_windows).items() if inspect.isfunction(fn) and "p_max" in inspect.signature(fn).parameters
                and "in-window electrical ceiling a silent step carries" in (fn.__doc__ or ""))
    print(f"  quiet row ceiling at {f}, 5 kW pump:", getattr(quiet_windows, name)({"silent_mode_power_fraction": f}, None, 5.0),
          "| pump's own silent window:", max(f, silent_mode.CAPACITY_FLOOR_FRACTION) * 5.0)
for end in (0, 24):
    cfg = {"day_start_hour": 7, "day_end_hour": end, "comfort_temp_day": 21, "comfort_temp_night": 19}
    oc = optimizer.OptimizationConfig(day_start_hour=7, day_end_hour=EntryConfig.from_mapping(cfg).day_end_hour, comfort_temp_day=21, comfort_temp_night=19)
    print(f"day end {end}: hours at the day temperature", sum(oc.get_comfort_temp(h) == 21 for h in range(24)),
          "| comfort_band:", [v.code for v in comfort_band.violations({}, cfg)])
same = {"day_start_hour": 7, "comfort_temp_day": 21, "comfort_temp_night": 21, "min_temperature": 18, "max_temperature": 24, "target_temperature": 21}
print("day end 0 sent by a service, night equal to day:", [v.code for v in comfort_band.violations({"day_end_hour": 0}, same)],
      "| night lower:", [v.code for v in comfort_band.violations({"day_end_hour": 0}, {**same, "comfort_temp_night": 19})])
c14 = {"comfort_temp_day": 14, "comfort_temp_night": 12, "target_temperature": 14, "min_temperature": 10, "max_temperature": 20}
oc = optimizer.OptimizationConfig(comfort_temp_day=EntryConfig.from_mapping(c14).comfort_temp_day)
print("comfort 14: planned day temperature", oc.get_comfort_temp(12), "| comfort_band:", [v.code for v in comfort_band.violations({}, c14)])

print("charging offset, loaded parameters against the refresh's:")
base = {"dhw_enabled": True, "dhw_combi_tank_enabled": True, "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0,
        "heat_pump_supply_temp_entity": "sensor.s"}
for name, over in {"active": {}, "switch off": {"dhw_combi_tank_enabled": False}, "no valve": {"mixing_valve_mode": "none"},
                   "small buffer": {"buffer_tank_volume": 35.0}, "no hot water": {"dhw_enabled": False}}.items():
    p = tm.ThermalParameters.from_config({**base, **over})
    pri = (flow_lift.charge_offset_priors(True, p) if len(inspect.signature(flow_lift.charge_offset_priors).parameters) == 2
           else flow_lift.charge_offset_priors(True, p.dhw_store.combi, p.pump_max_outlet_c))
    print(f"  {name}: {p.charge_offset_dhw_k} / {pri[1]}")
rng = np.random.default_rng(3); acc = []
for i in range(400):
    n = 24; plans = rng.uniform(0, 8, (5, n)); b = rng.uniform(0, 3, n)
    bill = tariff.PeakBilling(price_per_kw=float(rng.choice([0, -1, 45.0])), threshold_kw=float(rng.choice([0.0, 3.0, 6.0, np.inf])),
                              window_minutes=int(rng.choice([15, 60, 120])), dt_hours=float(rng.choice([0.25, 1.0])),
                              peaks_averaged=int(rng.integers(1, 4)), window_factors=None)
    hinge = float(rng.choice([0.05, 0.5]))
    acc.append(np.asarray(tariff.peak_cost_batch(plans, b, bill)).sum()); acc += [tariff.peak_cost_smooth(r, b, bill) for r in plans]
    acc += [tariff.peak_cost(r, b, bill) for r in plans]
import hashlib
print("peak charge, 400 random tariffs, digest", hashlib.sha256(np.asarray(acc, float).tobytes()).hexdigest()[:16])
