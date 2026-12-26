"""guardoff.py ROOT N MAP: planned_tank given the published walk, no part-load derate, against itself with its shortcut guard off."""
import collections
import dataclasses
import inspect
import sys
root, n = sys.argv[1], int(sys.argv[2])
sys.path[:0] = [root + "/tests/hastub", root + "/tests", root]
import numpy as np  # noqa: E402
from custom_components.heatpump_optimizer import cop_law, dhw_charges as dc, thermal_model as tm, valve_store as vs  # noqa: E402

rng = np.random.default_rng(7)
print(inspect.signature(cop_law.map_from_config))
try:
    MAP = cop_law.map_from_config(open(sys.argv[3]).read(), False)
except Exception as e:  # noqa: BLE001
    MAP = None
    print("map:", e)
print("map", type(MAP).__name__)
src = open(dc.__file__).read(); assert src.count("    if walk is not None and not alone:") == 1
OFF = dict(dc.__dict__); exec(compile(src.replace("    if walk is not None and not alone:", "    if False:"), dc.__file__, "exec"), OFF)
seen, worst, bad = collections.Counter(), 0.0, []
for case in range(n):
    b = lambda p=0.5: bool(rng.random() < p)  # noqa: E731
    p = dict(dhw_enabled=b(0.9), two_zone_enabled=b(), buffer_tank_volume=float(rng.choice([0, 100, 500, 750])),
             mixing_valve_mode=str(rng.choice(["none", "manual", "smart_write"])),
             cop_partload_derate=float(rng.choice([0.0, 0.0, 0.3])), pump_max_outlet_c=[None, 50.0, 55.0, 62.0][rng.integers(4)],
             charge_offset_dhw_k=float(rng.choice([0.0, 5.0, 12.0])), charge_offset_space_k=float(rng.choice([0.0, 5.0])),
             wood_tank_configured=b(0.4), dhw_wood_coil_enabled=b(0.3), dhw_combi_tank_enabled=b(0.3),
             dhw_tank_volume=float(rng.choice([80, 180, 500])), cop_map=MAP if b(0.3) else None,
             dhw_inlet_seasonal_amplitude=float(rng.choice([0.0, 5.0])))
    m = tm.ThermalModel(tm.ThermalParameters(**p))
    k = 48
    hum = [None, np.full(k, 85.0), np.where(rng.random(k) < 0.2, np.nan, 80.0)][rng.integers(3)]
    st = tm.ThermalState(dhw_temperature=float(rng.uniform(5, 68)), buffer_tank_temperature=float(rng.uniform(25, 60)),
                         wood_tank_temperature=float(rng.uniform(20, 85)) if p["wood_tank_configured"] and b(0.8) else None)
    w = tm.WeatherSeries(outdoor_temps=rng.uniform(-25, 20, k), humidity=hum,
                         external_heat_kw=rng.uniform(0, 3, k) if b(0.3) else None,
                         second_source=vs.SecondSource(capacity_kw=np.full(k, 2.0), design_spread_k=5.0) if b(0.2) else None,
                         room_heat_kw=rng.uniform(0, 1, (k, 2)) if b(0.2) else None)
    dhw, space = np.where(rng.random(k) < 0.4, rng.uniform(0, 3, k), 0.0), np.where(rng.random(k) < 0.6, rng.uniform(0, 3, k), 0.0)
    draws, dt = np.where(rng.random(k) < 0.3, rng.uniform(0, 4, k), 0.0), float(rng.choice([0.25, 0.5]))
    alone = lambda **o: m.simulate_trajectory_with_dhw(  # noqa: E731
        initial_state=dataclasses.replace(st), space_power_schedule=space, dhw_power_schedule=dhw,
        **{"weather": w, **o}, dt_hours=dt, dhw_draw_rates=draws)
    if p["cop_partload_derate"]:
        continue
    shared = dc.tank_shared(m)
    walk = alone(); held = dataclasses.asdict(st)
    before = dc.planned_tank(m, walk, alone, dhw, w, st.dhw_temperature, draws, dt)
    after = OFF["planned_tank"](m, walk, alone, dhw, w, st.dhw_temperature, draws, dt)
    assert before is walk[4] and after is not walk[4] and type(before) is type(after) and before.shape == after.shape
    assert repr(held) == repr(dataclasses.asdict(st))
    raw = m.simulate_dhw_only(st.dhw_temperature, dhw, w.outdoor_temps, draws, dt, w.humidity)
    gap = float(np.nanmax(np.abs(np.asarray(before) - after)))
    same = np.array_equal(before, after, equal_nan=True)
    seen["shared" if shared else "alone"] += 1
    seen["shared, and alone would differ" if shared and not np.array_equal(before, raw, equal_nan=True) else "-"] += 1
    if not same:
        worst = max(worst, gap)
        bad.append((case, round(gap, 9), {a: v for a, v in p.items() if a != "cop_map"}, p["cop_map"] is not None, hum is None))
print(dict(seen), "differ", len(bad), "worst", worst)
for x in bad[:6]:
    print(x)
