"""Reviewer's D12 probe (rev-4202): design 558aa60aa6 section 4 rows for part 2
that the PR's matrix does not cross. Per row: zero-capacity source == no source
bit for bit (plan and objective), and free fuel plans no more pump kWh than off."""
import math, itertools, sys
from datetime import datetime, timezone
import numpy as np
from heatpump_optimizer import optimizer as om
N = 24
st = np.arange(N)
out = -5.0 + 3.0 * np.sin(2 * np.pi * st / 96.0)
pr = 1.0 + 0.8 * np.sin(2 * np.pi * (st - 30) / 96.0)
def state(buf):
    kw = dict(room_temperature=20.5, slab_temperature=21.0, upper_floor_temperature=20.5,
              lower_floor_temperature=20.5, outdoor_temperature=-5.0)
    if buf is not None: kw["buffer_tank_temperature"] = buf
    return om.ThermalState(**kw)
def solve(p, cfg, buf, cap, cost):
    return om.HeatPumpOptimizer(om.ThermalModel(p), cfg).optimize(inputs=om.SolveInputs(
        state=state(buf), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc),
        forecast=om.ForecastSeries(prices=pr, outdoor_temps=out,
            second_source=None if cap is None else om.SecondSource(capacity_kw=np.full(N, cap), design_spread_k=5.0),
            source_cost=None if cost is None else np.full(N, cost))))
rows = []
for vol, mode, tz, tariff, combi in itertools.product(
        (10.0, 35.0, 1500.0), ("none", "manual", "smart_read", "smart_write"),
        (False, True), (False, True), (False, True)):
    kw = dict(mixing_valve_mode=mode, buffer_tank_volume=vol, two_zone_enabled=tz)
    if combi: kw.update(dhw_enabled=True, dhw_tank_volume=200.0, dhw_combi_tank_enabled=True)
    try:
        p = om.ThermalParameters(**kw)
    except Exception as e:
        rows.append((vol, mode, tz, tariff, combi, f"params-refused {e!r}")); continue
    p.mixing_valve_target = 21.0
    cfg = om.OptimizationConfig(peak_price_per_kw=5.0) if tariff else om.OptimizationConfig()
    try:
        off, zero, free = (solve(p, cfg, 35.0, None, None), solve(p, cfg, 35.0, 0.0, 0.0),
                           solve(p, cfg, 35.0, math.inf, 0.0))
    except Exception as e:
        rows.append((vol, mode, tz, tariff, combi, f"ERROR {e!r}")); continue
    null = (zero.power_schedule == off.power_schedule and zero.objective_value == off.objective_value
            and zero.source_kw_schedule is None)
    le = sum(free.power_schedule) <= sum(off.power_schedule) + 1e-9
    rows.append((vol, mode, tz, tariff, combi,
                 f"null={null} free<=off={le} pump_off={sum(off.power_schedule):.3f} pump_free={sum(free.power_schedule):.3f} "
                 f"src_free={0 if free.source_kw_schedule is None else sum(free.source_kw_schedule):.3f}"))
bad = 0
for r in rows:
    print(*r)
    bad += ("False" in r[-1]) or ("ERROR" in r[-1])
print(f"D12-PROBE rows={len(rows)} bad={bad}")
