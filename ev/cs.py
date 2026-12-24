"""Cycle surface part 1, the reviewer's own rows. usage: cs.py null <out> | groups | cut, PYTHONPATH naming the tree under test."""
import asyncio
import hashlib
import json
import random
import sys
from collections import Counter
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock

import numpy as np
from homeassistant.util import dt as dt_util
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import away, boost, coordinator as cm, early_cutoff as ec, pump_schedule as ps, rooms, zone_groups as zg, zone_solver as zs
from heatpump_optimizer.manual_plan import ManualOverride

NOW = datetime(2026, 1, 15, 12, 5, tzinfo=timezone.utc)
HEAD = hasattr(ps, "floor_rails")
R = random.Random(7)


def coord(data, room=21.0, out=2.0, upper=None, lower=None, zones=None):
    c = cm.HeatPumpOptimizerCoordinator(
        FakeHass({"switch.hp": FakeState("on", last_updated=NOW - timedelta(hours=2))}),
        FakeEntry(entry_id=f"cs{R.random()}", data={"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
                  "heat_pump_switch_entity": "switch.hp", "dhw_enabled": False, **data}))
    s = c._ctx._current_state
    s.room_temperature, s.outdoor_temperature, s.zone_temperatures = room, out, zones
    s.upper_floor_temperature, s.lower_floor_temperature = room if upper is None else upper, room if lower is None else lower
    return c


def pump(c):
    seen = []

    async def command(_h, _e, _c, _ch, on, reason):
        seen.append((on, reason))
    c._current_action = {"heat_pump_on": False}
    with mock.patch.object(cm, "_space_pump_to_drive", lambda _c: "switch.space"), mock.patch.object(cm.circulation, "command", command), \
            mock.patch.object(ps, "plan_commands_heat", lambda *_a: (False, False)):
        asyncio.run(c._async_drive_pumps())
    return seen


def pin(c):
    held = NS(channel_pins=lambda ch, _s, _st: [False] if ch == "space" else None)
    c._mode, c._manual_override = "comfort", NS(judge_now=lambda *a: ManualOverride.judge_now(held, *a))
    with mock.patch.object(cm, "apply_fixed_pin", lambda row, *_a: row), mock.patch.object(c, "_get_current_price", lambda: 1.0):
        c._fixed_mode_action()
    c._mode, c._manual_override = "auto", None
    return bool(held.released_space)


def cut(c, reading, plan_c, zone_plan=None):
    t0 = NOW - timedelta(minutes=5)
    c._optimization_result = NS(timestamps=[t0 + timedelta(minutes=15 * i) for i in range(8)], power_schedule=[1.5] * 8, dhw_power_schedule=[0.0] * 8,
                                room_temp_trajectory=[plan_c] * 9, zone_temps=zone_plan, upper_temp_trajectory=[plan_c] * 9, lower_temp_trajectory=[plan_c] * 9,
                                sensor_trajectory=lambda _t: next(iter(zone_plan.values())) if zone_plan else [plan_c] * 9)
    held = ec.CutoffState(cycle_end=NOW + timedelta(minutes=25))
    with mock.patch.object(ec, "_exempt", lambda *_a: None):
        ec.on_room_event(held, ec.CutoffInputs(c.arbiter_inputs, boost.held_for(c), c.entry, lambda coro, **_k: coro.close()),
                         NS(data={"new_state": FakeState(str(reading), unit="°C")}))
    return "cut" if held.cut_this_cycle else held.last_held


def coldest(c, plan):
    p = NS(**plan)
    return cm._sim_coldest(p, c._ctx._thermal_params) if HEAD else cm._sim_coldest(p)


def null():
    out, seen = [], Counter()
    for _ in range(400):
        two, t = R.random() < 0.5, R.uniform(19.5, 23.0)
        low = R.uniform(15.0, 19.5)
        c = coord({"target_temperature": t, "min_temperature": low, "house_heat_loss_coefficient": R.uniform(0.05, 0.4),
                   "room_temperature_entities": ["sensor.r", "sensor.q"], "mold_guard_enabled": R.random() < 0.3,
                   **({"two_zone_mode": "on", "upper_floor_heat_loss": R.uniform(0.05, 0.2), "lower_floor_heat_loss": R.uniform(0.05, 0.2)} if two else {})},
                  round(R.uniform(low - 0.6, t + 1.5), 1), out=R.uniform(-3, 12),
                  upper=round(R.uniform(low - 0.3, t + 1), 1), lower=round(R.uniform(low - 0.3, t + 1), 1))
        away_t = R.uniform(13, 18)
        c._away_state = R.choice((away.AwayState(), away.AwayState(active=True, hours_until_return=48.0, target_temperature=away_t, setback_temperature=away_t)))
        c._house_heat_loss_scale = R.uniform(0.7, 1.4)
        rooms.record(c, [rooms.RoomReading(e, v, problem=None if v else "stale") for e, v in
                         (("sensor.r", R.choice((None, round(R.uniform(low - 1, t), 1)))), ("sensor.q", round(R.uniform(low, t), 1)))])
        plan = {k: [R.uniform(15, 22) for _ in range(4)] if R.random() < 0.8 else [] for k in ("upper_temp_trajectory", "lower_temp_trajectory", "room_temp_trajectory")}
        c._optimization_result = None
        row = [c._guard_floor_hold(), pump(c), pin(c), c._space_demand_kw(), cut(c, round(R.uniform(t - 0.5, t + 1.5), 1), R.uniform(t - 1, t + 0.5)),
               coldest(c, {**plan, "zone_temps": {}})]
        seen.update([f"guard {row[0]}", f"pump {row[1][0][0]}", f"pin {row[2]}", f"cut {row[4]}"])
        out.append(repr(row))
    print("null: 400 houses without groups,", hashlib.sha256("\n".join(out).encode()).hexdigest()[:16], dict(sorted(seen.items())))
    open(sys.argv[2], "w").write(json.dumps(out))


def group(i, **kw):
    return zg.ZoneGroupSpec(f"g{i}", f"Zone {i}", **kw)


def groups():
    """The rail's floor per heated group: written out here from the design's table, and against the solve's own minimum."""
    bad, seen = Counter(), Counter()
    for _ in range(600):
        n, low, t = R.randint(1, 5), round(R.uniform(16, 19.5), 1), round(R.uniform(20, 23), 1)
        gs, want = [], []
        for i in range(n):
            mn = R.choice((None, round(R.uniform(8, 19), 1)))
            day = R.choice((None, round(R.uniform(max(mn or low, 15) + 1, 23.5), 1)))
            gs.append(group(i, emitter_share=R.choice((0.0, 0.3, 1.0)) if i else 1.0, comfort_min_c=mn, comfort_day_c=day,
                            comfort_max_c=None if mn is None else 24.0, area_share=R.uniform(0.5, 2), ua_share=R.uniform(0.5, 2)))
            want.append(low if mn is None else mn)
        temps = tuple(round(R.uniform(w - 1, w + 2), 1) for w in want)
        away_t = R.choice((None, round(R.uniform(12, 18), 1)))
        c = coord({"target_temperature": t, "min_temperature": low, "house_heat_loss_coefficient": 0.2, "zone_groups": zg.serialize_zone_groups(tuple(gs))}, zones=temps)
        if len(c._ctx._thermal_params.zone_groups) != n:
            raise SystemExit("the groups were not stored")
        if away_t is not None:
            c._away_state = away.AwayState(active=True, hours_until_return=48.0, target_temperature=away_t, setback_temperature=away_t)
            want = [min(w, away_t) for w in want]
        got = c._floor_rails(NOW)
        mine = [(a, w) for g, a, w in zip(gs, temps, want) if g.emitter_share > 0]
        solve = away.solve_bands(c._ctx._opt_config, c._ctx._thermal_params, c._away_state)[0]
        own = [z.min_temp for z in zs.zone_configs(replace(c._ctx._opt_config, **solve))]
        theirs = [(a, w) for g, a, w in zip(gs, temps, own) if g.emitter_share > 0]
        for name, ref in (("design", mine), ("solve", theirs)):
            bad[name] += len(got) != len(ref) or not np.allclose(np.array(got), np.array(ref))
        cold, near = any(a < w for a, w in mine), any(a < w + ps.SPACE_PUMP_FLOOR_MARGIN_C for a, w in mine)
        bad["guard"] += c._guard_floor_hold() != cold
        bad["pin"] += pin(c) != cold
        bad["pump"] += pump(c)[0][0] != near
        seen.update([f"cold {cold}", f"near {near}", f"away {away_t is not None}"])
    print("groups: wrong of 600:", dict(bad), dict(sorted(seen.items())))


def cuts():
    """A first group with a thermometer of its own, elsewhere than the house's indoor one."""
    cellar = group(0, emitter_share=0.5, sensor_entity="sensor.cellar", comfort_day_c=16.0, comfort_night_c=16.0, comfort_min_c=12.0, comfort_max_c=20.0)
    living = group(1, emitter_share=0.5, sensor_entity="sensor.indoor")
    data = {"target_temperature": 21.0, "min_temperature": 19.0, "house_heat_loss_coefficient": 0.2}
    for name, first, temps in (
        ("living room first, on the indoor thermometer, 21.2; cellar 16.5", False, (21.2, 16.5)),
        ("cellar first, on its own thermometer, 16.0; living room 21.2", True, (16.0, 21.2)),
        ("cellar first, at 13.0, under its target 16; living room 21.2", True, (13.0, 21.2)),
    ):
        gs = (cellar, living) if first else (replace(living, group_id="g0", sensor_entity=None), replace(cellar, group_id="g1"))
        c = coord({**data, "zone_groups": zg.serialize_zone_groups(gs)}, room=21.2, zones=temps)
        r = cut(c, 21.2, 21.2, {g.group_id: [16.0 if g.sensor_entity else 21.2] * 9 if g.sensor_entity != "sensor.indoor" else [21.2] * 9 for g in gs})
        tracked, held = [], ec.CutoffState()
        with mock.patch.object(ec, "async_track_state_change_event", lambda _h, e, _f: tracked.extend(e) or (lambda: None)):
            asyncio.run(ec.arm(held, c.arbiter_inputs, boost.held_for(c), lambda _f: None, NOW, entry=c.entry, spawn=lambda *_a, **_k: None))
        print(f"cut: {name}: limit {ec.threshold(c.arbiter_inputs(), NOW)}, listens to {tracked}, a reading of 21.2 there gives {r}")


dt_util.freeze(NOW)
{"null": null, "groups": groups, "cut": cuts}[sys.argv[1]]()
dt_util.freeze(None)
