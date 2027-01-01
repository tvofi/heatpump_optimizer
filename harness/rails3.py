"""Every reader of the comfort floors, cell by cell, in one tree: out.json [{config|state|zone|temp: [guard, pump, pin, block, block on resume]}, {config|state: [floors read, plan's floors]}]."""
import sys, json, asyncio, itertools
sys.path[:0] = ["tests", "custom_components"]
out = sys.argv[1]; sys.argv = sys.argv[:1]
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as cm, boost, away, zone_answers as za, zone_groups as zg
from heatpump_optimizer.manual_plan import ManualOverride
from heatpump_optimizer.thermal_model import ThermalParameters
from heatpump_optimizer.zone_solver import zone_configs
dt_util.DEFAULT_TIME_ZONE = timezone.utc
Z = za.ZoneAnswer
def form(*a):
    return za.build_groups(a, {"room_temperature_entities": ["sensor.r", "sensor.q"]}, ThermalParameters())
def stored(*rows):
    return zg.serialize_zone_groups([zg.ZoneGroupSpec(f"z{i}", f"Zone {i}", emitter_share=s, comfort_min_c=lo, comfort_day_c=d, comfort_night_c=n, comfort_max_c=hi)
                                     for i, (s, lo, d, n, hi) in enumerate(rows)])
L = Z("Living", day_c=21., area_m2=60.)
CONF = {"no zones": {}, "no zones, floor 16": {"min_temperature": 16.}, "two floors": {"two": 1},
 "form no targets": dict(zone_groups=form(Z("A"), Z("B"))), "form 17/17": dict(zone_groups=form(Z("Bed", day_c=17., night_c=17.), L)),
 "form 18/17": dict(zone_groups=form(Z("Bed", day_c=18., night_c=17.), L)), "form 23": dict(zone_groups=form(Z("Bath", day_c=23.), L)),
 "form 23/23": dict(zone_groups=form(Z("Bath", day_c=23., night_c=23.), Z("Rest"))), "form last 17": dict(zone_groups=form(Z("House"), Z("Bed", day_c=17.))),
 "form one zone 23": dict(zone_groups=form(Z("House", day_c=23.))), "form rooms": dict(zone_groups=form(Z("Bed", ("sensor.r",), day_c=18.), L._replace(rooms=("sensor.q",)))),
 "form cold store first": dict(zone_groups=form(Z("Store", emitter="none", day_c=12.), L)), "form store last": dict(zone_groups=form(L, Z("Store", emitter="none", day_c=12.))),
 "form floor 5": dict(zone_groups=form(Z("Cellar", day_c=5.), L)),
 "stored own floors": dict(zone_groups=stored((.5, 17., 19., 18., 22.), (.5, 20., 22., 21., 24.))),
 "stored targets only": dict(zone_groups=stored((.5, None, 17., 17., None), (.5, None, 23., None, None))),
 "stored max only": dict(zone_groups=stored((.5, None, None, None, 19.), (.5, None, None, None, None))),
 "stored store first": dict(zone_groups=stored((0., 5., 14., 14., 20.), (1., 20., 22., 21., 24.)))}
A = away.AwayState
STATE = {"home": ({}, None, 5., 12), "home night": ({}, None, 5., 2), "frost": ({}, None, -5., 12), "no outdoor": ({}, None, None, 12),
 "away 16": ({}, A(active=True, target_temperature=16., setback_temperature=16., hours_until_return=48.), 5., 12),
 "away 18": ({}, A(active=True, target_temperature=18., setback_temperature=18., hours_until_return=48.), 5., 12),
 "away 16 no outdoor": ({}, A(active=True, target_temperature=16., setback_temperature=16., hours_until_return=48.), None, 12),
 "recovery": ({}, A(active=True, recovery_active=True, target_temperature=16., setback_temperature=16., hours_until_return=3.), 5., 12),
 "holiday 17": (dict(hol=17.), None, 5., 12), "holiday 17 night": (dict(hol=17.), None, 5., 2), "night drop": (dict(night_temperature=17.), None, 5., 2)}
ids = itertools.count()
def coord(conf, st):
    extra, aw, outd, hour = STATE[st]; conf = {**conf, **extra}; two, hol = conf.pop("two", 0), conf.pop("hol", None)
    now = datetime(2026, 1, 15, hour, 5, tzinfo=timezone.utc); dt_util.freeze(now)
    data = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "target_temperature": 21., "min_temperature": 19.,
            "dhw_enabled": False, "heat_pump_switch_entity": "switch.hp", "room_temperature_entities": ["sensor.r", "sensor.q"], "house_heat_loss_coefficient": .2, **conf}
    c = cm.HeatPumpOptimizerCoordinator(FakeHass({"switch.hp": FakeState("on", last_updated=now - timedelta(hours=1))}), FakeEntry(entry_id=f"r{next(ids)}", data=data))
    c._hol = frozenset()
    if two: c._ctx._thermal_params.two_zone_enabled = True
    if hol:
        c._ctx = replace(c._ctx, _opt_config=replace(c._ctx._opt_config, holiday_comfort_day=hol, holiday_comfort_night=hol)); c._hol = frozenset([now.date()])
    if aw: c._away_state = aw
    s = c._ctx._current_state; s.outdoor_temperature = outd; c._r_now = now
    return c
def pump(c):
    seen = []
    async def command(_h, _e, _c, ch, on, _r): seen.append(on)
    c.adopt_action({"heat_pump_on": False})
    with mock.patch.object(cm, "_space_pump_to_drive", lambda _c: "switch.space"), mock.patch.object(cm.circulation, "command", command), \
         mock.patch.object(cm.pump_schedule, "plan_commands_heat", lambda *_a: (False, False)): asyncio.run(c._async_drive_pumps())
    return seen == [True]
def pin(c):
    held = NS(channel_pins=lambda ch, _s, _t: [False] if ch == "space" else None); o = []; was = c._mode
    c._mode = "comfort"; c._manual_override = NS(judge_now=lambda *a: o.append(ManualOverride.judge_now(held, *a)))
    with mock.patch.object(cm, "apply_fixed_pin", lambda row, *_a: row), mock.patch.object(c, "_get_current_price", lambda: 1.): c._fixed_mode_action()
    c._mode, c._manual_override = was, None
    return bool(held.released_space)
cells, floors = {}, {}
temps = [11 + .25 * i for i in range(56)]
for (name, conf), st in itertools.product(CONF.items(), STATE):
    c = coord(conf, st)
    with mock.patch.object(away, "holiday_dates", lambda *_a: c._hol):
        g = c._ctx._thermal_params.zone_groups; s = c._ctx._current_state; n = len(g) or (2 if conf.get("two") else 1)
        solved = replace(c._solve_hubs(96, banded=True)[0], holiday_dates=c._hol)
        plan = [round(z.min_temp, 3) for z in zone_configs(solved)] if g else [solved.min_temp]
        read = away.delivered_floors_c(c._ctx._opt_config, c._away_state, c._r_now, c._hol, s.outdoor_temperature, c._mold_floor_series)
        if hasattr(c, "comfort_floors_c"): assert tuple(read) == c.comfort_floors_c(c._r_now)
        floors[f"{name}|{st}"] = [[round(x, 3) for x in read], plan]
        for z, t in itertools.product(range(n), temps):
            zs = [25.] * n; zs[z] = t; s.room_temperature = zs[0]
            if g: s.zone_temperatures = tuple(zs)
            elif n == 2: s.upper_floor_temperature, s.lower_floor_temperature = zs
            row = [c._guard_floor_hold(), pump(c), pin(c)]
            snap = replace(c.arbiter_inputs(), house_measured=True, plan_stale=False); row += [str(boost.block_release_reason(c, "space", c._r_now, snap, resume=r)) for r in (False, True)]
            cells[f"{name}|{st}|{z}|{t}"] = row
json.dump([cells, floors], open(out, "w")); print(len(cells), "cells", len(floors), "floor rows")
