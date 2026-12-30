"""cap4942.py <kind>; cwd = tree. #4942: a 3.0 kW limit on a 5 kW pump, all day and for a window, per kind of store, 1/2/3 zones, size and price shape.
The issue's own house (lowercap.py) widened to every kind. Prints steps over the limit and the highest heating + hot water; a run without the limit is the control."""
import sys, logging; sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; logging.disable(logging.CRITICAL)
from datetime import datetime
import itertools, time, numpy as np
from heatpump_optimizer import optimizer as O, thermal_model as TM
kind = sys.argv[1]; ZN = tuple(map(int, sys.argv[2])) if len(sys.argv) > 2 else (1, 2, 3); n = 96; h = np.arange(n) / 4
P = {'night': np.where(h < 6, .3, 1.5), 'dips': np.where((h % 12 > 2) & (h % 12 < 5), .4, 1.4)}
G = [{"group_id": g, "label": g.upper(), "rooms": []} for g in 'abc']
def run(zones, litres, price, out, cap):
    c = {"mixing_valve_mode": "manual", "dhw_enabled": True, "buffer_tank_volume": litres * .5, "dhw_tank_volume": litres * .5, "buffer_max_temperature": 70.0, "house_heat_loss_coefficient": 0.2,
         "heat_pump_max_outlet_temp": 55.0, "heat_pump_max_power": 5.0}
    if kind != 'separate': c["combi_store"] = kind
    if kind == 'uniform': c["combi_charge_below"] = 0.7
    if zones == 2: c["two_zone_mode"] = "on"
    if zones == 3: c["zone_groups"] = G
    p = TM.ThermalParameters.from_config(c); assert p.one_store == (kind != 'separate'), kind
    assert (len(p.zone_groups) == 3) == (zones == 3) and (zones != 2 or p.two_zone_enabled)
    s = dict(zone_temperatures=(21., 21., 21.)) if zones == 3 else {}
    st = TM.ThermalState(room_temperature=21., slab_temperature=24., upper_floor_temperature=21., lower_floor_temperature=21., buffer_tank_temperature=45., dhw_temperature=50., outdoor_temperature=out, **s)
    z = np.zeros(n); more = {} if cap is None else {"limits": O.SolveLimits(power_caps_extra=cap)}
    r = O.HeatPumpOptimizer(TM.ThermalModel(p), O.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21., min_temp=20.7, max_temp=22.)).optimize(inputs=O.SolveInputs(
        state=st, forecast=O.ForecastSeries(prices=P[price], outdoor_temps=np.full(n, out), wind_speeds=z, precipitation=z, solar_radiation=z), start_time=datetime(2026, 1, 15), **more))
    heat, hot = np.asarray(r.power_schedule), np.asarray(r.dhw_power_schedule); both = heat + hot; lim = np.full(n, 5.) if cap is None else np.minimum(cap, 5.)
    return both, lim, hot, r
bad = 0; t = time.time()
for zones, litres, price, out in itertools.product(ZN, (300., 500.), ('night', 'dips'), (-8., 2.)):
    if ((litres == 500.) + (price == 'dips') + (out > 0)) % 2: continue  # half fraction: every pair of size, price and weather once
    if time.time() - t > 900: print('TIME', zones, litres, price, out); break
    row = []
    for name, cap in (('all day', np.full(n, 3.)), ('00-06', np.where(h < 6, 3., 99.))) + ((('none', None),) if out < 0 and price == 'night' else ()):
        both, lim, hot, r = run(zones, litres, price, out, cap); over = int((both > lim + 1e-6).sum()); bad += over
        row.append(f'{name}: over {over}, top in limit {both[lim < 5].max() if (lim < 5).any() else both.max():.3f}, hot {hot.sum()/4:.1f} kWh, both>0 in {int(((hot>0)&(both>hot+1e-9)).sum())} steps, {r.status}')
    print(kind, zones, 'zones', litres, price, out, '|', ' | '.join(row), flush=True)
print('RESULT', kind, 'steps over', bad)
