"""D6-s6-01: what one coordinator cycle publishes when its plan goes under a floor, over the D12 axes.

    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/plan_breach_matrix.py

Metric: per cell of zones x valve x hot water x compressor x limit, the plan sensors' ``floor_breach_c`` and
``floor_breach_causes`` and the notices raised, off a real ``_async_update_data`` at -15 C.
Second metric: per operation mode x breaching limit x hot water, what is left one cycle after a breaching
auto cycle and ``async_set_mode``, 24 h on with the limit still set.
Expected: ``bad_mode_cells`` 0: nothing left in a mode that does not solve, both surfaces in one that does; ``bad_cells`` 0; every no-limit cell publishes neither; a notice exists exactly where a figure is over 0.5.
Perturbation: ``--drop`` empties ``plan_breach.breach_of``; ``bad_cells`` then counts every breaching cell.
``--every-mode`` counts all modes as solving in ``plan_breach``; ``bad_mode_cells`` then counts every cell of off, comfort and boost.
Not run: a slab shunt (``const.TOPOLOGY_SLAB_SHUNT``), recorded as unmodelled and not selectable.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import itertools
import logging
import multiprocessing
import sys
from datetime import datetime, timedelta, timezone
from unittest import mock

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util

from heatpump_optimizer import const, plan_breach, sensor
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

NOW = datetime(2026, 2, 3, 5, 0, tzinfo=timezone.utc)
AXES = {
    "zones": {"one": {"two_zone_mode": "off"}, "two": {"two_zone_mode": "on"}},
    "valve": {"none": {}, "throttling": {"mixing_valve_mode": "smart_write", "mixing_valve_target": 22.0,
                                         "buffer_tank_volume": 500.0}},
    "dhw": {"off": {"dhw_enabled": False}, "on": {"dhw_enabled": True}},
    "compressor": {"modulating": {"compressor_modulation": "modulating"}, "on_off": {"compressor_modulation": "on_off"}},
    "limit": {
        "none": {},
        "fuse": {"main_fuse_amperes": 16, "main_fuse_phases": 3, "fuse_guard_enabled": True},
        "mode_space": {"heat_pump_mode_entity": "select.mode"},
        "mode_dhw": {"heat_pump_mode_entity": "select.mode"},
        "quiet_off": {"quiet_off_windows": "07:00-23:00"},
    },
}
MODES = ("Heating + DHW", "Heating", "DHW (Hot Water)", "Cooling", "Cooling + DHW")
CAUSE = {"fuse": "idle_fuse", "mode_space": "pump_mode", "mode_dhw": "pump_mode", "quiet_off": "quiet_off"}


def cycle(coord):
    """One whole update cycle; the payload Home Assistant would hold."""
    with mock.patch.object(dt_util, "now", lambda *a, **k: NOW), mock.patch.object(dt_util, "utcnow", lambda *a, **k: NOW):
        coord.data = asyncio.run(coord._async_update_data())
    return coord.data


def build(config, *, hass=None, entry_id="test_entry", house=10.9, mode="Heating", out=-15.0):
    hass = hass or FakeHass()
    for ent, val, unit in (("sensor.i", 20.5, "°C"), ("sensor.o", out, "°C"), ("sensor.h", house, "kW"),
                           ("sensor.p", 0.0, "kW"), ("select.mode", mode, None)):
        hass.states.set(ent, FakeState(str(val), unit=unit, attributes=None if unit else {"options": list(MODES)}))
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(entry_id=entry_id, data={
        "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.i",
        "outdoor_temp_entity": "sensor.o", "house_power_entity": "sensor.h", "heat_pump_power_entity": "sensor.p", **config}))
    coord._price_feed.rows = [{"total": 1.0, "level": "NORMAL", "starts_at": (NOW + timedelta(hours=k - 26)).isoformat()} for k in range(74)]
    coord._weather.rows = [{"datetime": (NOW + timedelta(hours=k)).isoformat(), "temperature": out, "wind_speed": 2.0,
                                "precipitation": 0.0, "humidity": 80.0} for k in range(48)]

    async def none():
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = none
    return coord


def published(coord):
    """``{kind: (figure, causes) or None}`` off the plan sensors, and ``{issue id: translation key}``."""
    seen = {}
    for kind, cls in (("space", sensor.SpaceHeatingPlanSensor), ("dhw", sensor.DHWHeatingPlanSensor)):
        entity = cls(coord, coord.entry)
        attrs = entity.extra_state_attributes if entity.available else {}
        seen[kind] = (attrs["floor_breach_c"], attrs["floor_breach_causes"]) if "floor_breach_c" in attrs else None
    return seen, {i[1]: i[2]["translation_key"] for i in getattr(coord.hass, "issues", []) if i[1].startswith("plan_below_")}


def judge(limit, dhw, info, seen, notices):
    """Whether one cell publishes what its solve reported, and names only its own limit."""
    if limit.startswith("mode_") and not info.get("mode_blocked_" + limit[5:]) and dhw == "on":
        return False  # the block never bit: the cell measured nothing
    want = {}
    for kind, stem, key in (("space", "plan_below_comfort_floor", "power_cap_breach_c"),
                            ("dhw", "plan_below_hot_water_floor", "dhw_floor_breach_c")):
        figure, got = info.get(key), seen[kind]
        if kind == "dhw" and dhw == "off":
            figure = None  # the sensor is unavailable, and a tank that is not there is not short
        if (figure is None) != (got is None) or (got and got[0] != round(figure, 2)):
            return False
        if got and set(got[1]) - {CAUSE.get(limit)}:
            return False
        if got and got[0] > 0.5:
            want[f"{stem}_test_entry"] = f"{stem}_{got[1][0]}" if got[1] else stem
    return notices == want and not (limit == "none" and any(seen.values()))


def cell(names):
    logging.disable(logging.CRITICAL)
    if "--drop" in sys.argv:
        plan_breach.breach_of = lambda *a: None
    config = {}
    for axis, name in zip(AXES, names):
        config.update(AXES[axis][name])
    coord = build(config, mode="DHW (Hot Water)" if names[-1] == "mode_space" else "Heating")
    info = cycle(coord)["predictive_info"]
    seen, notices = published(coord)
    return names, seen, sorted(notices.values()), judge(names[-1], names[2], info, seen, notices)


def mode_cell(names):
    """Whether ``mode`` keeps a breach raised in auto exactly when it solves."""
    global NOW
    logging.disable(logging.CRITICAL)
    if "--every-mode" in sys.argv:
        plan_breach.SOLVING_MODES = const.OPERATION_MODES
    mode, limit, dhw = names
    NOW = datetime(2026, 2, 3, 5, 0, tzinfo=timezone.utc)
    coord = build({**AXES["limit"][limit], **AXES["dhw"][dhw]}, mode="DHW (Hot Water)" if limit == "mode_space" else "Heating")
    cycle(coord)
    before = len(published(coord)[1])
    with mock.patch.object(dt_util, "now", lambda *a, **k: NOW), mock.patch.object(dt_util, "utcnow", lambda *a, **k: NOW):
        asyncio.run(coord.async_set_mode(mode, refresh=False))
    NOW += timedelta(hours=24)
    cycle(coord)
    seen, notices = published(coord)
    left = (sum(v is not None for v in seen.values()), len(notices))
    return names, before, left, before > 0 and (min(left) > 0 if mode in ("auto", "economy") else left == (0, 0))


if __name__ == "__main__":
    with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool:
        rows = pool.map(cell, list(itertools.product(*AXES.values())), chunksize=4)
        modes = pool.map(mode_cell, [(m, lim, dhw) for m in const.OPERATION_MODES for lim, dhw in (
            ("fuse", "off"), ("fuse", "on"), ("mode_space", "off"), ("mode_dhw", "on"), ("quiet_off", "off"), ("quiet_off", "on"))], chunksize=2)
    for names, seen, notices, ok in rows:
        print(" ".join(names), "| space", seen["space"], "| dhw", seen["dhw"], "|", notices or "no notice", "|", "ok" if ok else "BAD")
    for names, before, left, ok in modes:
        print("mode", *names, "| notices before", before, "| sensors, notices after", left, "|", "ok" if ok else "BAD")
    print(f"RESULT mode_cells={len(modes)} count")
    print(f"RESULT bad_mode_cells={sum(not r[3] for r in modes)} count")
    print(f"RESULT cells={len(rows)} count")
    print(f"RESULT bad_cells={sum(not r[3] for r in rows)} count")
    print(f"RESULT cells_with_notice={sum(bool(r[2]) for r in rows)} count")
