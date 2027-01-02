"""The group's own new checks alone (cut from its test file), on the production code of the tree named by PYTHONPATH."""
import sys, json
from harness import FakeEntry, FakeHass, FakeState, Results
from datetime import datetime, timedelta, timezone
import solve_state  # noqa: F401
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer import payload as _zr_payload
import zone_rows as _zr
R = Results("the group's own checks")
import asyncio as _zp_aio  # noqa: E402
import json as _zp_json  # noqa: E402

from heatpump_optimizer import rooms as _zp_rooms, sensor as _zp_sensor, services as _zp_services  # noqa: E402
from heatpump_optimizer import away as _zp_away, zone_answers as _zp_za, zone_groups as _zp_zg  # noqa: E402
from heatpump_optimizer import zone_solver as _zp_solver  # noqa: E402
from homeassistant.util import dt as _zp_dt  # noqa: E402
from dataclasses import replace as _zp_replace  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig as _ZpConfig  # noqa: E402
from heatpump_optimizer.zone_solver import zone_comforts as _zp_zones  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _ZpParams, ThermalState as _ZpState  # noqa: E402

#: The recorder's limit on one state's attributes, bytes.
_ZP_RECORDER_BYTES = 16384


def _zp_groups(k, label=None):
    return tuple(_zp_zg.ZoneGroupSpec(
        f"g{i}", label or f"Zone {i}", emitter_share=0.0 if i == 2 else 1.0 / k, ua_share=1.0 / k,
        sensor_entity=f"sensor.z{i}" if i else None, comfort_day_c=20.0, comfort_night_c=20.0, comfort_min_c=18.0 - 0.1 * i)
        for i in range(k))


def _zp_cycle(groups, extra=None, more_states=None):
    """One real cycle and solve of a house with ``groups``: zone 1's thermometer silent, the rest read."""
    now = datetime.now(timezone.utc)
    states = {f"sensor.z{i}": FakeState("20.5", last_updated=now - timedelta(minutes=7)) for i in range(2, len(groups))}
    states["sensor.indoor"] = FakeState("21.25", last_updated=now - timedelta(minutes=3))
    data = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
            "target_temperature": 21.0, "min_temperature": 19.0, "dhw_enabled": False,
            "night_min_offset": 0.0,  # the floors below are each group's own at any hour
            **({"zone_groups": _zp_zg.serialize_zone_groups(groups)} if groups else {}), **(extra or {})}
    states.update(more_states or {})
    coord = Coord(FakeHass(states), FakeEntry(data=data))

    async def _fetched():
        return 0

    start = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=2)
    coord._fetch_tibber_prices = _fetched
    coord._prices = [{"starts_at": (start + timedelta(hours=h)).isoformat(), "total": 1.0 + h % 5 / 5, "price": 1.0}
                     for h in range(50)]
    _zp_aio.run(coord._async_update_data())
    coord.data = coord._build_data_dict()
    plan = _zp_sensor.SpaceHeatingPlanSensor(coord, FakeEntry(data=data))
    return coord, plan, plan.extra_state_attributes


_zp_coord, _zp_plan, _zp_attrs = _zp_cycle(_zp_groups(3))


def _zp_limits(coord):
    """Each row's target and floor, and the figures the solve holds for that zone now."""
    now = _zp_dt.now()
    held = _zp_solver.zone_configs(coord._solve_hubs(96, banded=True)[0].in_force_at(now))
    rows = coord._build_data_dict()["zones"]
    hour = now.hour + now.minute / 60.0
    return ([(r["target_c"], r["min_c"]) for r in rows],
            [(round(c.get_comfort_temp(hour, when=now), 2), round(c.get_temp_bounds(hour, when=now)[0], 2)) for c in held])


def _zp_moved(extra=None, states=None, mode=None, away=False, groups=None):
    coord = _zp_cycle(groups or _zp_groups(3), extra, states)[0]
    if mode:
        coord._mode = mode
    if away:
        coord._away_state = _zp_away.AwayState(active=True, source="switch", setback_temperature=16.0, target_temperature=16.0)
    return _zp_limits(coord)


_zp_today = _zp_dt.now().date()
_zp_calendar = {"calendar.holidays": FakeState("on", attributes={
    "start_time": f"{_zp_today} 00:00:00", "end_time": f"{_zp_today + timedelta(days=1)} 00:00:00"})}
_zp_home = _zp_limits(_zp_coord)
_zp_modes = {
    "away": _zp_moved(away=True), "economy": _zp_moved(mode="economy"),
    "holiday": _zp_moved({"holiday_calendar_entity": "calendar.holidays", "holiday_comfort_day": 17.0,
                          "holiday_comfort_night": 16.5}, _zp_calendar,
                          groups=tuple(_zp_replace(g, comfort_day_c=None, comfort_night_c=None, comfort_min_c=None) for g in _zp_groups(3))),
}
R.check("zones: at home, away, in economy and on a holiday each row's target and floor are the solve's, and each mode moves them",
        _zp_home[0] == _zp_home[1] and all(rows == held != _zp_home[0] for rows, held in _zp_modes.values()),
        f"{_zp_home} {_zp_modes}")
_zp_rows = _zp_attrs.get("zones") or []
_zp_series = _zp_attrs.get("zone_forecast") or {}
R.check("zones: a solved three-zone house shows the card's declared shape, one series value per forecast row",
        not _zr.shape_faults(_zr_payload, _zp_attrs, len(_zp_attrs["forecast"])) and list(_zp_series) == ["g0", "g1", "g2"],
        f"{_zr.shape_faults(_zr_payload, _zp_attrs, len(_zp_attrs['forecast']))} {list(_zp_series)}")
R.check("... each series is its zone's planned air, not the house's room",
        _zp_series.get("g0") == [round(v, 2) for v in _zp_coord._optimization_result.zone_temps["g0"][1:len(_zp_series.get("g0", [])) + 1]],
        f"{_zp_series.get('g0', [])[:3]}")
R.check("... measured where a thermometer reads (the indoor one for the first zone), with its age; else the model's, with none",
        [(r["measured"], r["age_minutes"] is None, r["temperature"]) for r in _zp_rows][0::2]
        == [(True, False, 21.25), (True, False, 20.5)] and (_zp_rows[1]["measured"], _zp_rows[1]["age_minutes"]) == (False, None)
        and 2.9 < _zp_rows[0]["age_minutes"] < 4.0 and 6.9 < _zp_rows[2]["age_minutes"] < 8.0,
        f"{[(r['measured'], r['age_minutes'], r['temperature']) for r in _zp_rows]}")
R.check("... each zone's own limits and whether anything heats it",
        [(r["target_c"], r["min_c"], r["heated"]) for r in _zp_rows] == [(20.0, 18.0, True), (20.0, 17.9, True), (20.0, 17.8, False)],
        f"{[(r['target_c'], r['min_c'], r['heated']) for r in _zp_rows]}")
_zp_paged = _zp_cycle(tuple(_zp_replace(g, sensor_entity=None) for g in _zp_groups(3)))[2]["zones"]
R.check("... a later zone with no thermometer of its own (the options page's kind) takes no reading from the indoor one",
        [(r["measured"], r["age_minutes"] is None) for r in _zp_paged] == [(True, False), (False, True), (False, True)],
        f"{[(r['measured'], r['age_minutes'], r['temperature']) for r in _zp_paged]}")
_zp_dhw = _zp_sensor.DHWHeatingPlanSensor(_zp_coord, FakeEntry(data={})).extra_state_attributes
_zp_none = _zp_cycle(())[2]
R.check("zones, null control: the hot-water plan and a house without groups show neither attribute",
        not {"zones", "zone_forecast"} & (set(_zp_dhw) | set(_zp_none)), f"{sorted({'zones', 'zone_forecast'} & set(_zp_none))}")

# 32 zones, the most a house stores, each under the longest label the form takes, in four-byte characters.
_zp_max = _zp_groups(32, "\U0001F3E0" * _zp_za.LABEL_MAX_CHARS)
_zp_full = _zp_rooms.zones_published(
    _ZpParams(zone_groups=_zp_max), _ZpState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0),
    _ZpConfig(zones=_zp_zones(_zp_max)), datetime.now(timezone.utc), [(20.55, 1234.5)] * 32,
    {"groups": {g.group_id: {"verdict": "always_calling", "call_share": 0.4567} for g in _zp_max}})["zones"]
_zp_recorded = {key: value for key, value in _zp_attrs.items() if key not in _zp_plan._unrecorded_attributes}
_zp_bytes = [len(_zp_json.dumps(v, ensure_ascii=False).encode()) for v in (_zp_full, _zp_recorded)]
R.check("zones: 32 zones' rows, and what the recorder keeps of the plan, are each within 16,384 bytes",
        len(_zp_full) == 32 and max(_zp_bytes) <= _ZP_RECORDER_BYTES and {"zones", "zone_forecast"} <= _zp_plan._unrecorded_attributes,
        f"{_zp_bytes}")


def _zp_saves(place):
    try:
        _zp_services.SERVICE_SCHEMA_APPLY_TOPOLOGY({"positions": {place: [1, 2]}})
    except Exception:  # noqa: BLE001 - voluptuous's Invalid, whatever the stub calls it
        return False
    return True


_zp_drawn = [_zp_zg.zone_place(g) for g in ("g0", "upstairs-2", "a" * 32)]
R.check("layout: every box a zone group draws can be moved, and no free edge or malformed place is stored",
        all(map(_zp_saves, _zp_drawn)) and not any(map(_zp_saves, ("zone_", "zone_a>b", "zone_A", "zone_" + "a" * 33, "tank>zone_a"))),
        f"{[_zp_saves(p) for p in _zp_drawn]}")

# -- #4931 widened: every worker caller stays silent at WARNING under WORKER_STOPPING
print(json.dumps({k: str(v)[:80] for k, v in vars(R).items() if not k.startswith("_")}, default=str)[:300])
