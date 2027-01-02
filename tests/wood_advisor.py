#!/usr/bin/env python3
"""#796: a default-on sensor must not render Unknown while it is available.

    PYTHONPATH=tests/hastub python3 tests/wood_advisor.py

Home Assistant paints ``available=True`` and ``native_value is None`` as
Unknown — the same string it uses for an integration that has thrown.
``_WaitsForEvidenceMixin`` exists so that case is Unavailable instead.
``WoodCheaperBinarySensor`` already gates the same ``wood_fuel.ready`` key
and answers "nothing to report right now" with ``False``, not with None.

The one-line ``available`` gate on ``ready`` is not the fix: it only
silences installs that lack the furnace. On a wood-ready payload with no
``night_advice`` (the normal ``action == "none"`` branch after #795) the
sensor is still available-and-None. The rule below uses that payload, so a
ready-gate without a published idle state still fails.
"""
from __future__ import annotations

import asyncio
import sys

from harness import FakeCoordinator, FakeEntry, FakeHass, Results

from heatpump_optimizer import sensor

R = Results("Wood-burn advisor availability (#796)")
ENTRY = FakeEntry()


def _collect(data: dict | None):
    added = []

    def add_entities(entities):
        added.extend(entities)

    coordinator = FakeCoordinator(data)
    ENTRY.runtime_data = coordinator
    asyncio.run(sensor.async_setup_entry(FakeHass(), ENTRY, add_entities))
    return added


def _enabled_default(entity) -> bool:
    return getattr(type(entity), "_attr_entity_registry_enabled_default", True)


def _mute_reporters(data: dict | None) -> list[str]:
    """Enabled-by-default sensors that are available while publishing None.

    Same question the D8-02 judge adopted: read-only, default-on, available,
    and the published state is None. Driven through ``async_setup_entry`` so
    a later default-on sensor is in the population without being named here.
    """
    names = []
    for entity in _collect(data):
        if not _enabled_default(entity):
            continue
        if entity.available and entity.native_value is None:
            names.append(type(entity).__name__)
    return sorted(names)


def _advisor(data: dict | None) -> sensor.WoodBurnAdvisorSensor:
    return sensor.WoodBurnAdvisorSensor(FakeCoordinator(data), ENTRY)


DEFAULT = {"mode": "auto"}
WOOD_IDLE = {
    "mode": "auto",
    "wood_fuel": {"ready": True, "cheaper": False, "wood_tank_temperature": 55.0},
}
WOOD_LIGHT = {
    "mode": "auto",
    "wood_fuel": {
        "ready": True,
        "wood_tank_temperature": 24.0,
        "night_advice": {
            "action": "light",
            "text": "light Thu 23:00",
            "when": "2026-01-01T23:00:00",
            "reason": "cheap night and a low tank",
        },
    },
}

R.section("The instance")

_default = _advisor(DEFAULT)
R.check(
    "without a wood furnace the advisor is unavailable, not Unknown",
    (not _default.available) and _default.native_value is None,
    f"available={_default.available} value={_default.native_value!r}",
)

_idle = _advisor(WOOD_IDLE)
R.check(
    "wood-ready with no advice publishes an idle state, not Unknown",
    _idle.available and _idle.native_value == "none",
    f"available={_idle.available} value={_idle.native_value!r}",
)

_light = _advisor(WOOD_LIGHT)
R.check(
    "wood-ready with light advice still publishes the text",
    _light.available and _light.native_value == "light Thu 23:00",
    f"available={_light.available} value={_light.native_value!r}",
)

_unread = _advisor({"mode": "auto", "wood_fuel": {"ready": True, "cheaper": False}})
R.check(
    "#5170 wood-ready with no tank reading is unavailable and waits for wood_tank",
    (not _unread.available)
    and _unread._waiting_for == "wood_tank"
    and _unread.native_value is None,
    f"available={_unread.available} waiting={_unread._waiting_for!r} value={_unread.native_value!r}",
)
R.check(
    "#5170 wood-ready with a 0.0 C tank reading is available, not treated as missing",
    _advisor(
        {"mode": "auto", "wood_fuel": {"ready": True, "cheaper": False, "wood_tank_temperature": 0.0}}
    ).available,
)
R.check(
    "#5170 without wood ready the advisor still waits for wood_furnace",
    _advisor({"mode": "auto", "wood_fuel": {"ready": False, "cheaper": False}})._waiting_for
    == "wood_furnace",
)

R.section("The rule, not a roster")

# Population is every default-on sensor async_setup_entry adds. The
# predicate is the pair of payloads that differ only by night_advice:
# a sensor whose None is caused by a missing power key (or any other
# absent field) is in both sets; a sensor whose None is caused by
# missing night_advice leaves the light set. Naming WoodBurnAdvisor
# here would be the fourteenth roster entry the finding refused.
_idle_mute = set(_mute_reporters(WOOD_IDLE))
_light_mute = set(_mute_reporters(WOOD_LIGHT))
_caused_by_missing_advice = sorted(_idle_mute - _light_mute)
R.check(
    "no default-on sensor is available-and-None only because night_advice is absent",
    _caused_by_missing_advice == [],
    f"idle-only mute={_caused_by_missing_advice}",
)
R.check(
    "the idle payload is the one-line gate's null control",
    _idle.available,
    "a ready-gate alone would pass the no-furnace check and fail the idle state",
)

R.section("The COP guard, not a hole")

# A record with no outdoor temperature folds to COP 0.0 through wood_fuel's
# own _force_float, so this is reachable on a real payload, not a unit-test
# contrivance. `price / cop` raises on a zero COP and would silently flip the
# comparison on a negative one; cheaper_hour_count must SKIP such an hour.
# The positive control beside it shows the guard is not rejecting every hour.
from heatpump_optimizer.wood_fuel import cheaper_hour_count

try:
    _zero_cop = cheaper_hour_count(
        wood_sek=1.0, prices=[1.0], cops=[0.0],
        runs=[True],
    )
except ZeroDivisionError as _zero_cop_err:
    _zero_cop = _zero_cop_err
R.check(
    "an hour whose COP is zero is skipped, not divided by",
    _zero_cop == 0,
    f"cops=[0.0] -> {_zero_cop!r}",
)
R.check(
    "and a usable COP still counts the hour when wood is cheaper",
    cheaper_hour_count(
        wood_sek=1.0, prices=[10.0], cops=[3.0],
        runs=[True],
    )
    == 1,
    "a guard that skipped every hour would hide the real comparison",
)

# A tie is not cheaper: 0.75 / 3.0 is exactly 0.25, both representable, so the
# strict bound decides it. The step a hair above the tie is the control.
from heatpump_optimizer.wood_fuel import cheaper_steps

_tie = cheaper_steps(0.25, [0.75, 0.7500001], [3.0, 3.0], [True, True])
R.check(
    "wood at exactly the pump's heat cost is not cheaper, just below it is",
    _tie == [False, True],
    repr(_tie),
)
_short = [
    cheaper_steps(0.25, [3.0] * p, [3.0] * k, [True] * r)
    for p, k, r in ((1, 2, 2), (2, 1, 2), (2, 2, 1))
]
R.check(
    "the steps end with the shortest of prices, COPs and schedule",
    _short == [[True]] * 3,
    repr(_short),
)

R.section("Today's cheaper windows and the lighting window")

# Driven through the production view builder. A ready config at 1275 SEK/m3
# of mixed packed wood at 75 % burns at 1275 / (1700 * 0.75) = 1.0 SEK/kWh;
# with a flat COP of 3 the pump's heat costs price / 3, so wood is cheaper
# exactly on the steps priced above 3.0.
from datetime import datetime as _dt, timedelta as _td, timezone as _tz

from heatpump_optimizer import binary_sensor as _bs
from heatpump_optimizer.wood_fuel import build_wood_fuel_view

_WOOD_READY = {
    "wood_tank_top_entity": "sensor.wood_tank_top",
    "external_heat_detection_enabled": True,
    "wood_type": "mixed",
    "wood_packing": "packed",
    "wood_price_sek_m3": 1275.0,
    "wood_furnace_efficiency": 75.0,
}
_DAY0 = _dt(2026, 1, 15, 0, 0, tzinfo=_tz.utc)
# 30 hourly steps: today and the first six hours of tomorrow.
_STAMPS = [_DAY0 + _td(hours=i) for i in range(30)]


def _wood_view(cheap_steps, off_steps=(), config=None):
    n = len(_STAMPS)
    return build_wood_fuel_view(
        _WOOD_READY if config is None else config,
        prices=[4.0 if i in cheap_steps else 1.0 for i in range(n)],
        cops=[3.0] * n,
        runs=[i not in off_steps for i in range(n)],
        timestamps=_STAMPS,
        forecast_kw=[],
        local_tz=_tz.utc,
    )


def _at(hour, minute=0):
    return (_DAY0 + _td(hours=hour, minutes=minute)).isoformat()


def _lighting(view):
    return view.get("lighting_start"), view.get("lighting_end")


# Two cheaper runs today (06-08 and 17-20), a cheaper step at 12 while the
# pump is planned off, and a cheaper step tomorrow at 02.
_two = _wood_view({6, 7, 12, 17, 18, 19, 26}, off_steps={12})
R.check(
    "a day with two cheaper runs gives two windows, each contiguous run once",
    _two.get("cheaper_windows")
    == [
        {"start": _at(6), "end": _at(8)},
        {"start": _at(17), "end": _at(20)},
    ],
    repr(_two.get("cheaper_windows")),
)
R.check(
    "the lighting window opens the default 60 min before the first window "
    "and closes at its start",
    _lighting(_two) == (_at(5), _at(6)),
    repr(_lighting(_two)),
)
_lead90 = _wood_view({6, 7}, config={**_WOOD_READY, "wood_lighting_lead_minutes": 90})
R.check(
    "the lead time is the configured option",
    _lighting(_lead90) == (_at(4, 30), _at(6)),
    repr(_lighting(_lead90)),
)
_lead_views = {}
for _lead in ("0", "240", "1440", "1440.5", "1e12", "-5", "nan"):
    try:
        _lead_views[_lead] = _lighting(
            _wood_view({6, 7}, config={**_WOOD_READY, "wood_lighting_lead_minutes": float(_lead)})
        )
    except (OverflowError, ValueError) as _exc:
        _lead_views[_lead] = repr(_exc)
R.check(
    "a lead inside [0, a day] is its own: 0 lights at the window's start, 240 four hours "
    "before, and a day's lead lights now",
    _lead_views["0"] == (_at(6), _at(6)) and _lead_views["240"] == (_at(2), _at(6))
    and _lead_views["1440"] == (_at(0), _at(6)),
    repr(_lead_views),
)
R.check(
    "a stored lead outside [0, a day] is the default 60 min: 1e12 does not overflow "
    "the window's datetime, and a negative or NaN lead is not one",
    all(_lead_views[_bad] == (_at(5), _at(6)) for _bad in ("1440.5", "1e12", "-5", "nan")),
    repr(_lead_views),
)
_now_open = _wood_view({0, 1})
R.check(
    "a window open at the plan's first step lights now, never in the past",
    _lighting(_now_open) == (_at(0), _at(0)),
    repr(_lighting(_now_open)),
)
_off_day = _wood_view({12}, off_steps={12})
R.check(
    "a cheaper step while the pump is planned off is not a window",
    _off_day.get("cheaper_windows", []) == [] and _lighting(_off_day) == (None, None),
    repr(_off_day.get("cheaper_windows")),
)
_tomorrow = _wood_view({26})
R.check(
    "a cheaper step tomorrow is counted but is not one of today's windows",
    _tomorrow.get("cheaper_windows", []) == []
    and _tomorrow.get("cheaper_hour_count") == 1,
    repr(_tomorrow.get("cheaper_windows")),
)
_CET = _tz(_td(hours=1))
_local = build_wood_fuel_view(
    _WOOD_READY,
    prices=[4.0 if i in (22, 23) else 1.0 for i in range(30)],
    cops=[3.0] * 30,
    runs=[True] * 30,
    timestamps=_STAMPS,
    forecast_kw=[],
    local_tz=_CET,
)
R.check(
    "today is the local day: at UTC+1 the 23:00 UTC step is tomorrow, and the "
    "window is published in local time",
    _local.get("cheaper_windows")
    == [{"start": "2026-01-15T23:00:00+01:00", "end": "2026-01-16T00:00:00+01:00"}],
    repr(_local.get("cheaper_windows")),
)
# PR #3728 review (wood_fuel cheaper_windows/_attach_windows): a naive plan
# stamp is UTC under any host zone (drift.utc_instant), never the host's. The
# same 22:00-23:00 UTC cheap steps, naive, built under a Tokyo host, must give
# the aware build's windows; read with the host zone they land nine hours off.
import os as _os
import time as _time

_saved_host_tz = _os.environ.get("TZ")
_os.environ["TZ"] = "Asia/Tokyo"
_time.tzset()
try:
    _host_took = _time.localtime(1768435200).tm_gmtoff == 9 * 3600  # 2026-01-15
    _naive_local = build_wood_fuel_view(
        _WOOD_READY,
        prices=[4.0 if i in (22, 23) else 1.0 for i in range(30)],
        cops=[3.0] * 30,
        runs=[True] * 30,
        timestamps=[ts.replace(tzinfo=None) for ts in _STAMPS],
        forecast_kw=[],
        local_tz=_CET,
    )
finally:
    if _saved_host_tz is None:
        _os.environ.pop("TZ", None)
    else:
        _os.environ["TZ"] = _saved_host_tz
    _time.tzset()
R.check(
    "a naive plan stamp is UTC under a non-UTC host zone: the windows and the "
    "lighting window equal the aware build's",
    _host_took
    and _naive_local.get("cheaper_windows") == _local.get("cheaper_windows")
    and _lighting(_naive_local) == _lighting(_local),
    f"host zone took {_host_took}, {_naive_local.get('cheaper_windows')!r} "
    f"{_lighting(_naive_local)!r}",
)
from heatpump_optimizer.wood_fuel import cheaper_windows as _cheaper_windows

_one_step = _cheaper_windows(_STAMPS[:1], [True], _tz.utc)
R.check(
    "a one-step plan has no measurable step, so it gives no window (and does "
    "not index a second stamp)",
    _one_step == [] and _cheaper_windows(_STAMPS[:2], [True, False], _tz.utc)
    == [(_STAMPS[0], _STAMPS[1])],
    repr(_one_step),
)
_never = _wood_view(set())
R.check(
    "null control: a day wood never beats the pump gives no windows and no "
    "lighting window",
    _never.get("cheaper_windows", []) == []
    and _lighting(_never) == (None, None)
    and _never.get("cheaper_hour_count") == 0,
    repr(_never),
)
_attrs = _bs.WoodCheaperBinarySensor(
    FakeCoordinator({"wood_fuel": _two}), ENTRY
).extra_state_attributes
R.check(
    "the wood sensor publishes the windows and the lighting window as attributes",
    _attrs.get("cheaper_windows") == _two["cheaper_windows"]
    and (_attrs.get("lighting_start"), _attrs.get("lighting_end"))
    == (_at(5), _at(6)),
    repr(_attrs),
)
_null_attrs = _bs.WoodCheaperBinarySensor(
    FakeCoordinator({"wood_fuel": _never}), ENTRY
).extra_state_attributes
R.check(
    "and with no window it publishes an empty list and no lighting window",
    _null_attrs.get("cheaper_windows") == []
    and (_null_attrs.get("lighting_start"), _null_attrs.get("lighting_end"))
    == (None, None),
    repr(_null_attrs),
)

R.section("The wood-window notification blueprint")

# Read as Home Assistant reads it: ``!input`` is a reference to a declared
# input. Every declared input is used and every reference is declared, so an
# input renamed on one side only is refused.
import pathlib as _pl

import yaml as _yaml

_BP_NAME = "notify_wood_cheaper_window.yaml"
_BP_TEXT = (
    _pl.Path(__file__).resolve().parent.parent / "blueprints" / "automation" / _BP_NAME
).read_text()


class _Input(str):
    pass


class _BpLoader(_yaml.SafeLoader):
    pass


_BpLoader.add_constructor(
    "!input", lambda loader, node: _Input(loader.construct_scalar(node))
)
_BP = _yaml.load(_BP_TEXT, Loader=_BpLoader)


def _refs(node):
    if isinstance(node, _Input):
        yield str(node)
    elif isinstance(node, dict):
        for v in node.values():
            yield from _refs(v)
    elif isinstance(node, list):
        for v in node:
            yield from _refs(v)


_bp_inputs = set(_BP["blueprint"]["input"])
_used = set(_refs({k: v for k, v in _BP.items() if k != "blueprint"}))
R.check(
    "every declared blueprint input is referenced, and every reference declared",
    bool(_bp_inputs) and _bp_inputs == _used,
    f"declared-only {sorted(_bp_inputs - _used)}, undeclared {sorted(_used - _bp_inputs)}",
)
R.check(
    "the blueprint names its own import URL and its author, as its siblings do",
    _BP["blueprint"]["source_url"].endswith("/blueprints/automation/" + _BP_NAME)
    and _BP["blueprint"]["author"] == "tvofi",
    repr((_BP["blueprint"].get("source_url"), _BP["blueprint"].get("author"))),
)
R.check(
    "it listens to the wood sensor's window attribute and a daily time",
    {(t.get("platform"), t.get("attribute")) for t in _BP["trigger"]}
    == {("time", None), ("state", "cheaper_windows")},
    repr(_BP["trigger"]),
)

# The templates, rendered against the production sensor's attributes. CI's
# fast lane installs no jinja2 (tests/requirements-ci.txt), so this arm runs
# where it is installed: the HA helpers below are the few the blueprint calls,
# shaped as Home Assistant's are, with local time fixed at UTC.
try:
    from jinja2.nativetypes import NativeEnvironment as _Env
except ImportError:
    _Env = None
R.section(
    "The blueprint's templates against a fixture state"
    + ("" if _Env is not None else " -- NOT RENDERED: jinja2 is not installed")
)
if _Env is not None:

    def _ts(value):
        if isinstance(value, (int, float)):
            return float(value)
        return _dt.fromisoformat(str(value)).timestamp()

    def _render(template, ctx):
        env = _Env()
        env.filters["timestamp_custom"] = lambda ts, fmt: _dt.fromtimestamp(
            ts, _tz.utc
        ).strftime(fmt)
        env.filters["slugify"] = lambda s: "_".join(str(s).lower().split())
        env.globals.update(
            as_timestamp=_ts,
            state_attr=lambda eid, attr: ctx["_attrs"].get(attr),
            now=lambda: ctx["_now"],
            today_at=lambda hms: ctx["_now"].replace(
                hour=int(hms[:2]), minute=int(hms[3:5]), second=0
            ),
            device_attr=lambda dev, attr: "Pixel 8",
        )
        if not isinstance(template, str):
            return template
        return env.from_string(template).render(
            **{k: v for k, v in ctx.items() if not k.startswith("_")}
        )

    def _run(attrs, now, trigger, **inputs):
        defaults = {
            k: v.get("default") for k, v in _BP["blueprint"]["input"].items()
        }
        defaults["notify_device"] = "device-1"
        defaults.update(inputs)
        ctx = {"_attrs": attrs, "_now": now, "trigger": trigger}
        for name, tpl in _BP["variables"].items():
            ctx[name] = _render(
                defaults[str(tpl)] if isinstance(tpl, _Input) else tpl, ctx
            )

        def cond(c):
            if isinstance(c, str):
                return _render(c, ctx) is True
            # Lazy, as Home Assistant's or/and conditions stop at the first
            # decisive member.
            parts = (cond(x) for x in c["conditions"])
            return any(parts) if c["condition"] == "or" else all(parts)

        sent = all(cond(c) for c in _BP["condition"])
        action = _BP["action"][0]
        return sent, {
            "action": _render(action["action"], ctx),
            "title": _render(defaults[str(action["data"]["title"])], ctx),
            "message": _render(defaults[str(action["data"]["message"])], ctx),
        }

    class _State:
        def __init__(self, attrs, state="on"):
            self.attributes = attrs
            self.state = state

    _daily = {"id": "daily"}
    _sent, _note = _run(_attrs, _DAY0.replace(hour=6), _daily)
    R.check(
        "on a day with two windows the daily send fires and names both windows "
        "and the lighting window in local time",
        _sent
        and "06:00–08:00, 17:00–20:00" in _note["message"]
        and "between 05:00 and 06:00" in _note["message"]
        and _note["action"] == "notify.mobile_app_pixel_8",
        repr((_sent, _note)),
    )
    _sent_daily_off, _ = _run(_attrs, _DAY0.replace(hour=6), _daily, notify_on_replan=False)
    _all_open = {
        **_attrs,
        "cheaper_windows": [{"start": _at(5), "end": _at(8)}],
        "lighting_start": _at(5),
        "lighting_end": _at(5),
    }
    _sent_daily_open, _ = _run(_all_open, _DAY0.replace(hour=6), _daily)
    R.check(
        "the daily send fires on its own trigger: with the follow-up off, and "
        "on a day whose only window is already open at the send time",
        _sent_daily_off is True and _sent_daily_open is True,
        repr((_sent_daily_off, _sent_daily_open)),
    )
    _sent_null, _ = _run(_null_attrs, _DAY0.replace(hour=6), _daily)
    R.check(
        "null control: on a day with no cheaper window it stays silent",
        _sent_null is False,
        repr(_sent_null),
    )
    _first_only = {**_attrs, "cheaper_windows": _attrs["cheaper_windows"][:1]}
    _replan = {
        "id": "replan",
        "from_state": _State(_first_only),
        "to_state": _State(_attrs),
    }
    _sent_new, _ = _run(_attrs, _DAY0.replace(hour=10), _replan)
    R.check(
        "a replan that brings a new upcoming window after the send time follows up",
        _sent_new is True,
        repr(_sent_new),
    )
    _same = {**_replan, "from_state": _State(_attrs)}
    _sent_same, _ = _run(_attrs, _DAY0.replace(hour=10), _same)
    _sent_early, _ = _run(_attrs, _DAY0.replace(hour=5), _replan)
    R.check(
        "and one whose windows did not change, or that lands before the send "
        "time, does not",
        _sent_same is False and _sent_early is False,
        repr((_sent_same, _sent_early)),
    )
    _sent_off, _ = _run(_attrs, _DAY0.replace(hour=10), _replan, notify_on_replan=False)
    R.check(
        "with the follow-up input off, the same new window sends nothing",
        _sent_off is False,
        repr(_sent_off),
    )
    _sent_open, _ = _run(_attrs, _DAY0.replace(hour=17, minute=30), _replan)
    R.check(
        "a new window that is already open when the replan lands sends nothing",
        _sent_open is False,
        repr(_sent_open),
    )

    def _reshaped(windows):
        return {**_replan, "from_state": _State({**_attrs, "cheaper_windows": windows})}

    _w1, _w2 = _attrs["cheaper_windows"]
    _reshapes = {
        "end moved 15 min": [_w1, {**_w2, "end": _at(19, 45)}],
        "start moved 15 min": [_w1, {**_w2, "start": _at(17, 15)}],
        "split by one off step": [
            _w1, {"start": _at(17), "end": _at(18)}, {"start": _at(19), "end": _at(20)},
        ],
    }
    _reshape_sent = {
        k: _run(_attrs, _DAY0.replace(hour=10), _reshaped(v))[0]
        for k, v in _reshapes.items()
    }
    R.check(
        "a replan that only moves or splits an announced window, so it still "
        "overlaps one, sends nothing",
        not any(_reshape_sent.values()),
        repr(_reshape_sent),
    )
    _back = {
        "id": "replan",
        "from_state": _State({}, state="unavailable"),
        "to_state": _State(_attrs),
    }
    _sent_back = _run(_attrs, _DAY0.replace(hour=10), _back)[0]
    _sent_unknown = _run(
        _attrs, _DAY0.replace(hour=10), {**_back, "from_state": _State({}, state="unknown")}
    )[0]
    _sent_nofrom = _run(_attrs, _DAY0.replace(hour=10), {**_back, "from_state": None})[0]
    R.check(
        "the sensor coming back from unavailable or unknown, or first appearing, "
        "re-announces nothing: there is no previous window list to compare",
        _sent_back is False and _sent_unknown is False and _sent_nofrom is False,
        repr((_sent_back, _sent_unknown, _sent_nofrom)),
    )
    _flush_attrs = {**_attrs, "cheaper_windows": [_w1, _w2, {"start": _at(20), "end": _at(21)}]}
    _flush = {
        "id": "replan",
        "from_state": _State(_attrs),
        "to_state": _State(_flush_attrs),
    }
    _sent_flush = _run(_flush_attrs, _DAY0.replace(hour=10), _flush)[0]
    _before_attrs = {**_attrs, "cheaper_windows": [_w1, {"start": _at(16), "end": _at(17)}, _w2]}
    _sent_before = _run(
        _before_attrs, _DAY0.replace(hour=10),
        {**_flush, "to_state": _State(_before_attrs)},
    )[0]
    R.check(
        "a new window flush against an announced one, after it (20:00-21:00 "
        "against 17:00-20:00) or before it (16:00-17:00), shares no time with "
        "it, so it is new and follows up",
        _sent_flush is True and _sent_before is True,
        repr((_sent_flush, _sent_before)),
    )
    _late_attrs = {
        **_attrs,
        "cheaper_windows": [_w1, {"start": _at(22), "end": _at(23)}],
    }
    _late_replan = {
        "id": "replan",
        "from_state": _State({**_attrs, "cheaper_windows": [_w1]}),
        "to_state": _State(_late_attrs),
    }
    _late_before = _run(_late_attrs, _DAY0.replace(hour=20, minute=30), _late_replan)[0]
    _late_after = _run(_late_attrs, _DAY0.replace(hour=21, minute=30), _late_replan)[0]
    _late_set = _run(
        _late_attrs, _DAY0.replace(hour=21, minute=30), _late_replan,
        followup_until="23:59:00",
    )[0]
    R.check(
        "no follow-up after the configured time (default 21:00), and one when "
        "the time is set later",
        _BP["blueprint"]["input"]["followup_until"]["default"] == "21:00:00"
        and _late_before is True and _late_after is False and _late_set is True,
        repr((_late_before, _late_after, _late_set)),
    )

# The pump-heat price is the chart's space COP, heat_price.space_heat_cops: the
# solve's space_cop derated at the step's space draw alone (#4001 carry 1; it
# was the total draw, R10-PARTLOAD-RESIDUE). Driven through the coordinator's
# one entry, ``wood_fuel_from_parts``, on production ``ThermalParameters``:
# band 1-3 kW, derate 0.1, so a step drawing 3 kW of space heat delivers it at
# COP 3 * 0.9 = 2.7. At 2.85 SEK/kWh the linear price is 0.95 (< wood's 1.0)
# and the derated one 1.0556 (> 1.0): wood is cheaper there only once the draw
# is read. A step at the 1 kW floor keeps factor 1, and derate 0 is the null.
from types import SimpleNamespace as _NS

from heatpump_optimizer.thermal_model import ThermalParameters as _TP
from heatpump_optimizer.thermal_model import partload_factor as _plf
from heatpump_optimizer.wood_fuel import wood_fuel_from_parts as _from_parts


def _parts_view(derate, space, dhw, tank=None, partload_at=_plf, n_out=None,
                price=2.85):
    tp = _TP(min_electrical_power=1.0, max_electrical_power=3.0,
             cop_partload_derate=derate)
    n = len(_STAMPS)
    result = _NS(
        timestamps=_STAMPS, prices=[price] * n,
        space_cop=[3.0] * (n if n_out is None else n_out),
        heat_pump_on_schedule=[True] * n,
        power_schedule=space, dhw_power_schedule=dhw,
    )
    return _from_parts(
        _WOOD_READY, external_heat=_NS(suppressing=False),
        opt_config=_NS(dt_hours=1.0, min_temp=20.0), thermal_params=tp,
        tank_c=tank, result=result,
        local_tz=_tz.utc, partload_at=partload_at,
    )


def _count(derate, space, dhw=0.0, **kw):
    n = len(_STAMPS)
    return _parts_view(derate, [space] * n, [dhw] * n, **kw).get(
        "cheaper_hour_count")


_N = len(_STAMPS)
_wood_counts = [_count(0.1, 3.0), _count(0.1, 1.0, 2.0), _count(0.1, 1.0, 0.0), _count(0.0, 3.0)]
R.check(
    "the wood advisor prices pump heat at the derated COP of the step's compressor "
    "level: 3 kW space and 1+2 kW two-leg steps read wood-cheaper, 1 kW alone and "
    "derate 0 do not",
    _wood_counts == [_N, _N, 0, 0],
    repr(_wood_counts),
)
# Edges of the draw read. 2.5 kW derates to 0.925 (1.027, cheaper), so each
# reading of a missing draw is told apart from its alternative.
_edges = [
    # no partload_at (the default): the view prices at the COP alone
    _count(0.1, 3.0, partload_at=None),
    # a non-finite space draw is 0 kW, and the 2.5 kW of hot water is not read
    _parts_view(0.1, [float("nan")] * _N, [2.5] * _N).get("cheaper_hour_count"),
    # no hot-water schedule: the space draw alone, as with one
    _parts_view(0.1, [2.5] * _N, None).get("cheaper_hour_count"),
    # a plan 6 steps shorter than the COP list: the tail keeps its COP
    _parts_view(0.1, [3.0] * (_N - 6), [0.0] * (_N - 6), n_out=_N).get(
        "cheaper_hour_count"),
]
R.check(
    "the derate reads only what the plan publishes: no partload_at, a "
    "non-finite space draw (0 kW), a missing hot-water schedule and steps "
    "past the plan's schedules (no factor) price as stated",
    _edges == [0, 0, _N, _N - 6],
    repr(_edges),
)
# The night scan reads the same derated COP: a low tank (25 C over a 20 C
# floor) is told to light only where the derated pump heat is dearer than wood.
_night = [_parts_view(d, [3.0] * _N, [0.0] * _N, tank=25.0).get(
    "night_advice", {}).get("action")
          for d in (0.1, 0.0)]
R.check(
    "the night advice prices pump heat at the derated COP of the plan's space "
    "draw: light at derate 0.1, no advice at derate 0",
    _night == ["light", None],
    repr(_night),
)
# With no space COP published the night scan keeps its flat COP 3 (no draw
# read): at 3.3 SEK/kWh the pump heat is 1.1, dearer than wood's 1.0, so it
# lights; at 2.7 it is 0.9 and it does not.
_no_out = [_parts_view(0.1, [3.0] * _N, [0.0] * _N, tank=25.0, n_out=0, price=p).get(
    "night_advice", {}).get("action") for p in (3.3, 2.7)]
R.check(
    "with no space COP the night advice prices pump heat at a flat "
    "COP of 3: light at 3.3 SEK/kWh, no advice at 2.7",
    _no_out == ["light", None],
    repr(_no_out),
)

# #5170: build_wood_fuel_view publishes wood_tank_temperature only when ready
# and read, so WoodBurnAdvisorSensor waits for wood_tank when unread and stays
# silent (no new key) when not ready.
_wf_view_kwargs = dict(
    prices=[4.0] * _N, cops=[3.0] * _N, runs=[True] * _N,
    timestamps=_STAMPS, forecast_kw=[], comfort_min=19.0, local_tz=_tz.utc,
)
_wf_read_cold = build_wood_fuel_view(_WOOD_READY, wood_tank_temperature=24.0, **_wf_view_kwargs)
_wf_read_zero = build_wood_fuel_view(_WOOD_READY, wood_tank_temperature=0.0, **_wf_view_kwargs)
_wf_read_warm = build_wood_fuel_view(
    _WOOD_READY, prices=[1.0] * _N, cops=[3.0] * _N, runs=[True] * _N,
    timestamps=_STAMPS, forecast_kw=[], wood_tank_temperature=55.0,
    comfort_min=19.0, local_tz=_tz.utc,
)
_wf_read_none = build_wood_fuel_view(_WOOD_READY, wood_tank_temperature=None, **_wf_view_kwargs)
_wf_not_ready_temp = build_wood_fuel_view(
    {**_WOOD_READY, "wood_furnace_enabled": False},
    wood_tank_temperature=24.0,
    **_wf_view_kwargs,
)
R.check(
    "#5170 build_wood_fuel_view publishes wood_tank_temperature when ready and read (including 0.0 C)",
    _wf_read_cold.get("wood_tank_temperature") == 24.0
    and _wf_read_zero.get("wood_tank_temperature") == 0.0
    and _wf_read_warm.get("wood_tank_temperature") == 55.0
    and "night_advice" not in _wf_read_warm
    and "wood_tank_temperature" not in _wf_read_none
    and "wood_tank_temperature" not in _wf_not_ready_temp,
    repr((_wf_read_cold.get("wood_tank_temperature"), _wf_read_zero.get("wood_tank_temperature"),
          _wf_read_warm.get("wood_tank_temperature"), "wood_tank_temperature" in _wf_read_none,
          "wood_tank_temperature" in _wf_not_ready_temp)),
)
_wf_unread_sensor = _advisor({"mode": "auto", "wood_fuel": _wf_read_none})
_wf_warm_sensor = _advisor({"mode": "auto", "wood_fuel": _wf_read_warm})
R.check(
    "#5170 advisor waits for wood_tank on an unread view and says none on a warm read view",
    (not _wf_unread_sensor.available)
    and _wf_unread_sensor._waiting_for == "wood_tank"
    and _wf_warm_sensor.available
    and _wf_warm_sensor.native_value == "none",
    repr((_wf_unread_sensor.available, _wf_unread_sensor._waiting_for,
          _wf_warm_sensor.available, _wf_warm_sensor.native_value)),
)

from heatpump_optimizer import wood_fuel as _wf_mod

_na_a, _na_b = _wf_mod._no_advice(), _wf_mod._no_advice()
_na_exits = [
    _wf_mod.night_advice(now=_STAMPS[0], prices=[], timestamps=[], cops=[], wood_sek=1.0, tank_soc=0.2),
    _wf_mod.night_advice(now=_STAMPS[0], prices=[1.0], timestamps=[_STAMPS[0]], cops=[3.0], wood_sek=0.0, tank_soc=0.2),
    _wf_mod.night_advice(now=_STAMPS[0], prices=[1.0], timestamps=[_STAMPS[0]], cops=[3.0], wood_sek=1.0, tank_soc=0.5),
]
R.check(
    "wood_fuel._no_advice returns a fresh no-advice record at each exit",
    _na_a == _na_b and _na_a is not _na_b and all(r == _na_a for r in _na_exits)
    and len({id(r) for r in _na_exits}) == 3,
    repr((_na_a, _na_exits)),
)

# Boundary checks for R12-SEAM-kernel-time predicates in wood_fuel.py.
from zoneinfo import ZoneInfo as _ZoneInfo  # noqa: E402
from heatpump_optimizer.wood_fuel import (  # noqa: E402
    INVALID_WOOD_SLOTS as _INVALID_WOOD_SLOTS,
    _scan_wood_night,
    _wood_slots_error,
    wood_slots_to_kw as _wood_slots_to_kw,
)

_wf_tz = _ZoneInfo("Europe/Stockholm")
_wf_t0 = _dt(2026, 10, 25, 2, 0, tzinfo=_wf_tz, fold=0)  # 00:00Z
_wf_t48 = (_wf_t0.astimezone(_tz.utc) + _td(hours=48)).astimezone(_wf_tz)
# when == now is included (step 0 beats nothing); when == horizon_end (step 1) is excluded.
_wf_best_now, _ = _scan_wood_night(_wf_t0, [10.0, 100.0], [_wf_t0, _wf_t48], [2.0, 2.0], 1.0, 2)
_wf_best_end, _ = _scan_wood_night(_wf_t0, [0.0, 100.0], [_wf_t0, _wf_t48], [2.0, 2.0], 1.0, 2)
R.check(
    "_scan_wood_night includes when == now and excludes when == horizon_end",
    _wf_best_now == 0 and _wf_best_end is None,
    f"best_now={_wf_best_now} best_end={_wf_best_end}",
)
_wf_stamps = [_wf_t0, (_wf_t0.astimezone(_tz.utc) + _td(minutes=15)).astimezone(_wf_tz)]
_wf_zero = _wood_slots_to_kw(
    [{"liters": 0.0, "start": _wf_stamps[0].isoformat(), "end": _wf_stamps[1].isoformat()}],
    _wf_stamps, 0.25, "unknown", "packed", 75.0,
)
_wf_neg = _wood_slots_to_kw(
    [{"liters": -10.0, "start": _wf_stamps[0].isoformat(), "end": _wf_stamps[1].isoformat()}],
    _wf_stamps, 0.25, "birch", "packed", 75.0,
)
R.check(
    "wood_slots_to_kw skips zero and negative liters before computing rate",
    _wf_zero == [0.0, 0.0] and _wf_neg == [0.0, 0.0],
    f"zero={_wf_zero} neg={_wf_neg}",
)
_wf_eq_a = "2026-10-25T02:00:00+02:00"
_wf_eq_b = "2026-10-25T01:00:00+01:00"
R.check(
    "_wood_slots_error refuses zero liters and equal UTC instants across offset spellings",
    _wood_slots_error([{"liters": 0.0, "start": _wf_stamps[0].isoformat(), "end": _wf_stamps[1].isoformat()}], _wf_stamps)
    == _INVALID_WOOD_SLOTS
    and _wood_slots_error([{"liters": 10.0, "start": _wf_eq_a, "end": _wf_eq_b}], _wf_stamps)
    == _INVALID_WOOD_SLOTS
    and _wood_slots_error([{"liters": 10.0, "start": _wf_stamps[0].isoformat(), "end": _wf_stamps[1].isoformat()}], _wf_stamps)
    is None,
    "boundary refusal mismatch",
)
_wf_grid3 = [(_wf_t0.astimezone(_tz.utc) + _td(minutes=15 * i)).astimezone(_wf_tz) for i in range(3)]
_wf_end3 = (_wf_t0.astimezone(_tz.utc) + _td(minutes=30)).astimezone(_wf_tz)
_wf_mid = _wood_slots_to_kw(
    [{"liters": 10.0, "start": _wf_grid3[1].isoformat(), "end": _wf_end3.isoformat()}],
    _wf_grid3, 0.25, "birch", "packed", 75.0,
)
R.check(
    "wood_slots_to_kw uses half-open step overlap [ts, ts + step) vs [start, end)",
    _wf_mid[0] == 0.0 and _wf_mid[1] > 0.0 and _wf_mid[2] == 0.0,
    f"mid={_wf_mid}",
)

# R12-WOOD-NIGHT-1 (#4708): the night scan prices pump heat through the owner,
# heat_price.raw_heat_prices, so a step without a usable price or COP is no
# evidence either way. Read as free heat it advised skipping the stove.
from datetime import datetime, timedelta, timezone  # noqa: E402

from heatpump_optimizer.wood_fuel import _scan_wood_night, night_advice  # noqa: E402

_NOW = datetime(2026, 12, 1, 18, tzinfo=timezone.utc)
_STAMPS = [_NOW + timedelta(hours=i) for i in range(24)]


def _night(late, cop=3.0, wood=0.5):
    """(scan, advice on a full tank) with hours 0-5 at 3.0 and tomorrow at ``late``."""
    prices, cops = [3.0] * 6 + [late] * 18, [3.0] * 6 + [cop] * 18
    return (
        _scan_wood_night(_NOW, prices, _STAMPS, cops, wood, 24),
        night_advice(now=_NOW, prices=prices, timestamps=_STAMPS, cops=cops, wood_sek=wood, tank_soc=0.9)["action"],
    )


_unusable = {repr(v): _night(v) for v in (None, float("nan"), float("inf"), float("-inf"), "n/a", True)}
R.check(
    "R12-WOOD-NIGHT-1 (#4708) a missing or non-finite price tomorrow is not free pump heat",
    set(_unusable.values()) == {((0, False), "none")},
    repr(_unusable),
)
_no_cop = {repr(c): _night(0.9, cop=c) for c in (None, float("nan"), float("inf"), 0.0, -1.0)}
R.check(
    "R12-WOOD-NIGHT-1 (#4708) nor is a missing, non-finite or non-positive COP",
    set(_no_cop.values()) == {((0, False), "none")},
    repr(_no_cop),
)
_known = [_night(v) for v in (0.9, 0.0, -0.3, 3.0, "0.9")]
R.check(
    "R12-WOOD-NIGHT-1 null control: a known cheap, free or negative price still advises skipping, a dear one does not",
    _known == [((0, True), "skip")] * 3 + [((0, False), "none"), ((0, True), "skip")],
    repr(_known),
)

sys.exit(R.close("wood-advisor checks"))
