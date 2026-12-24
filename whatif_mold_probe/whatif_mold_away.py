"""The mold guard's floor in the live plan and in a what-if of the same house, home and away.

A house without zone groups at 21 C in, -5 C out, 70 % humidity, mold guard on, target 21.
RUN: PYTHONPATH=tests/hastub python3 mold.py
"""
import asyncio, os, sys
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import numpy as np
from harness import FakeEntry, FakeHass, FakeState
from plants import _LC_DATA
from homeassistant.util import dt as sa
from heatpump_optimizer import coordinator as cm, away
from heatpump_optimizer.optimizer import optimize_in_process

RH = os.environ.get('RH', '70')


def coord_at(now, state, more={}):
    hass = FakeHass()
    hass.states.set('sensor.indoor', FakeState('21.0')); hass.states.set('sensor.outdoor', FakeState('-5.0'))
    pool = ThreadPoolExecutor(max_workers=2)
    hass.async_add_executor_job = lambda fn, *a: asyncio.get_running_loop().run_in_executor(pool, fn, *a)
    c = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={
        **_LC_DATA, 'indoor_temp_entity': 'sensor.indoor', 'outdoor_temp_entity': 'sensor.outdoor',
        'indoor_humidity_entity': 'sensor.rh', 'mold_guard_enabled': os.environ.get('GUARD', '1') == '1', **more}))
    c._prices = [{'starts_at': (now + timedelta(hours=h)).isoformat(), 'total': 0.5 + 0.2 * (h % 4)} for h in range(24)]
    c._ctx.publish(c, cm.replace(cm._ctx_of(c)._current_state, room_temperature=21.0, outdoor_temperature=-5.0))
    hass.states.set('sensor.rh', FakeState(RH, last_updated=sa.utcnow()))
    if state is not None:
        c._away_state = state
    return c


async def run(now, state):
    c = coord_at(now, state)

    async def none(*_a, **_k):
        raise cm.ProcessWorkerUnavailable('x')
    cm._await_process = none
    seen = []
    real = cm.optimize_in_process

    def hooked(opt, inp):
        seen.append(inp); return real(opt, inp)
    cm.optimize_in_process = hooked
    try:
        rec = c._solve_record(cm.plan_step_start(now), c._forecast_arrays(now))
        c._optimization_result = optimize_in_process(rec.optimizer(), rec.inputs)
        out = await c.async_simulate({'power_cap_kw': 1000.0}, limited=False)
    finally:
        cm.optimize_in_process = real
    f = lambda a: None if a is None else (round(float(np.min(a)), 2), round(float(np.max(a)), 2))
    return rec, seen[-1], out, f


now = datetime(2026, 12, 15, 12, 0, tzinfo=sa.DEFAULT_TIME_ZONE)
sa.freeze(now)
A = away.AwayState
cases = {
    'home (null)': None,
    'away, no return in the plan': A(active=True, target_temperature=16.0),
    'away, back in 6 h': A(active=True, target_temperature=16.0, return_time=now + timedelta(hours=6), hours_until_return=6.0),
}
for name, st in cases.items():
    rec, inp, out, f = asyncio.run(run(now, st))
    print(f"{name:30s} live floor {f(rec.inputs.limits.min_temp_floors)} target {rec.config.target_temp} min {rec.config.min_temp} | what-if floor {f(inp.limits.min_temp_floors)}"
          f" | coldest live {out.get('baseline_min_room_temperature')} what-if {out.get('min_room_temperature')} | cost {out.get('baseline_cost')} -> {out.get('simulated_cost')} {out.get('error') or ''}", flush=True)


async def readers(now, state):
    """The three price tiles and the fuse advisor through their own entry points, after a solve of ``state``'s house."""
    from unittest import mock
    from heatpump_optimizer import price_tiles, solve_gate
    c = coord_at(now, state, {'price_tiles_enabled': True, 'main_fuse_amperes': 20})

    async def none(*_a, **_k):
        raise cm.ProcessWorkerUnavailable('x')
    cm._await_process = none
    rec = c._solve_record(cm.plan_step_start(now), c._forecast_arrays(now))
    c._optimization_result = optimize_in_process(rec.optimizer(), rec.inputs)
    seen, real = [], c.async_simulate

    async def spy(overrides, **how):
        out = await real(overrides, **how)
        seen.append((dict(overrides), *(out.get(k) for k in (
            'baseline_cost', 'simulated_cost', 'baseline_min_room_temperature', 'min_room_temperature', 'error'))))
        return out
    c.async_simulate = spy
    with mock.patch.object(solve_gate, 'admit_background', lambda _g: True):
        for _ in price_tiles.TILE_NAMES:
            await c._maybe_refresh_price_tile(rec)
        await c._maybe_run_fuse_advisor(rec)
    return seen, price_tiles.published(price_tiles.book(c), now.date()), c._fuse_advisor


if os.environ.get('READERS'):
    for name in ('home (null)', 'away, no return in the plan'):
        seen, tiles, fuse = asyncio.run(readers(now, cases[name]))
        print(f'READERS {name}: asked, cost plan, cost what-if, coldest plan, coldest what-if')
        for row in seen:
            print('READERS  ', row)
        print('READERS   tiles', tiles)
        print('READERS   advisor', fuse, flush=True)
