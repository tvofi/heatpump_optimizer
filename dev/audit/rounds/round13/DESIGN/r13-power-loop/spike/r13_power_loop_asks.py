"""Which solves carry a held level: a real coordinator with a loop that holds 3.2 kW, each question asked in turn.

Every job handed to the worker is listed with the lowest level its optimizer books and whether it plans whole runs at it.
Runs on the spike of round 1 and on this one: ``PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r13_power_loop_asks.py``
"""
import asyncio
import os
import sys
from datetime import datetime, timedelta, timezone

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from heatpump_optimizer import power_loop, solve_gate, whatif  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_start  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

NOW = datetime(2026, 1, 15, 12, 7, tzinfo=timezone.utc)
CALLS, LEVEL, FAILED = [], [None], []


def inline(fn, a, _cancelled=None):
    """The worker's job, run here; what it was built on is noted first."""
    for x in a:
        for o in x if isinstance(x, tuple) else (x,):
            if hasattr(o, "model") and hasattr(o, "config"):
                CALLS.append((fn.__name__, round(float(o.model.params.min_electrical_power), 3), bool(o.config.clamp_planned_levels)))
    return fn(*a)


cm._run_in_process = inline
power_loop.LoopState.held_kw = lambda self, now: LEVEL[0]


def check(name, got, want):
    ok = got == want
    FAILED.extend([] if ok else [name])
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {got}" + ("" if ok else f", wanted {want}"), flush=True)


def install():
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={
        "tibber_token": "x", "weather_entity": "weather.home", "dhw_tank_volume": 0.0, "two_zone_mode": "off", "price_tiles_enabled": True,
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "fuse_guard_enabled": True,
        "main_fuse_amperes": 25.0, "main_fuse_phases": 1}))
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                      "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(50)]
    coord._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0,
                                "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def nothing():
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nothing
    return hass, coord


def levels():
    got = sorted(set(CALLS))
    CALLS.clear()
    return got


async def cycle(coord):
    """One update; the background questions it would ask are left to the caller."""
    advisor, tile = coord._maybe_run_fuse_advisor, coord._maybe_refresh_price_tile

    async def later(_record):
        return None
    coord._maybe_run_fuse_advisor = coord._maybe_refresh_price_tile = later
    await coord._async_update_data()
    coord._maybe_run_fuse_advisor, coord._maybe_refresh_price_tile = advisor, tile


async def go():
    hass, coord = install()
    await asyncio.gather(*getattr(hass, "_tasks", []))
    gate = solve_gate.gate_for(coord)
    await cycle(coord)
    low = coord._ctx._thermal_params.min_electrical_power if hasattr(coord, "_ctx") else coord._thermal_params.min_electrical_power
    own = ("optimize_in_process", round(float(low), 3), False)
    check("with no level held the plan is the house's own", levels(), [own])
    answer = await coord.async_simulate({}, limited=False)
    await cycle(coord)
    again = await coord.async_simulate({}, limited=False)
    print(f"     an ask that changes nothing answers {answer.get('cost_delta')}, and {again.get('cost_delta')} after a second plan")
    CALLS.clear()
    print(f"     the fuse leaves the pump {min(coord._solve_record(plan_step_start(dt_util.now()), coord._forecast_arrays(dt_util.now())).inputs.limits.power_caps_extra):.2f} kW at the least")

    # the pump holds 3.2 kW; the plan in force is still the house's own
    LEVEL[0] = 3.2
    now = dt_util.now()
    record = coord._solve_record(plan_step_start(now), coord._forecast_arrays(now))
    CALLS.clear()
    gate.background_taken = False
    await coord._maybe_run_fuse_advisor(record)
    got = levels()
    check("the fuse advisor's solves are the house's own", sorted({c[1:] for c in got}), [own[1:]])
    check("and it has its answer for a week", coord._fuse_advisor.get("candidate_fuse_a"), 20)
    await coord.async_simulate({"power_cap_kw": 4.5}, limited=False, base=record, steady=True)
    check("the 75 % power tile's solves are the house's own", sorted({c[1:] for c in levels()}), [own[1:]])

    # the next plan takes the level up
    await cycle(coord)
    check("the plan is solved on the level", levels(), [("optimize_in_process", 3.2, True)])
    due, coord._fuse.due = coord._fuse.due, dt_util.now() - timedelta(days=1)
    gate.background_taken = False
    now = dt_util.now()
    record = coord._solve_record(plan_step_start(now), coord._forecast_arrays(now))
    CALLS.clear()
    await coord._maybe_run_fuse_advisor(record)
    check("the advisor asks nothing while the plan in force is on a level", levels(), [])
    coord._fuse.due = due
    answer = await coord.async_simulate({}, limited=False)
    check("the card's ask about now is solved on the plan's level", levels(), [("optimize_in_process", 3.2, True)])
    await cycle(coord)
    again = await coord.async_simulate({}, limited=False)
    print(f"     an ask that changes nothing answers {answer.get('cost_delta')}, and {again.get('cost_delta')} after a second plan on the level")
    CALLS.clear()
    await coord.async_simulate({"power_cap_kw": 2.5}, limited=False)
    check("with a cap under the level it is the house's own", levels(), [own])
    await coord.async_simulate({"min_temp": 19.0}, limited=False, steady=True)
    check("its two held starts are the house's own", sorted({c for c in levels() if c[0] == "optimize_in_process"}),
          [own, ("optimize_in_process", 3.2, True)])

    # the run ended
    LEVEL[0] = None
    await cycle(coord)
    check("after the stop the plan is the house's own again", levels(), [own])
    kept = whatif.state_for(coord)
    print(f"     kept live pair: {kept.live_steady is not None}")


dt_util.freeze(NOW)
try:
    asyncio.run(go())
finally:
    dt_util.freeze(None)
print(f"{len(FAILED)} failed")
sys.exit(1 if FAILED else 0)
