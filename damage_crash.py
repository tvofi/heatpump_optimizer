"""R13-NUMBER-DOOR: one stored number at a time is damaged on disk; the house starts from it and lives two quarter-hours.

    python3 damage.py TREE HOUSE DISK OUT [--part I/N] [--known FILE ...]
    python3 damage.py --compare OUT_BASE OUT_HEAD

DISK is what life.py left (its ``.disk.json``). Of every kind of stored number (a path with its list places,
its date or hour keys and the ledger's line names taken out; the snapshots' copies are left out) the last one is replaced by each of DAMAGE, one at a time, and the whole
coordinator starts from those files. OUT gets a line per case: what raised while loading or updating, which
published or stored figure is no number or beyond a million, and every leaf that is not as in the undamaged house.
``--known`` leaves out the kinds of number another OUT already has. RESULT lines carry the counts.
"""
from __future__ import annotations

import argparse
import asyncio
import collections
import copy
import hashlib
import json
import math
import re
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from life_crash import BASE, HOUSES, timeless, walk

DROP = object()
DAMAGE = {"text": "abc", "number as text": "21.5", "null": None, "true": True, "list": [1.0], "1e300": 1e300, "minus one": -1,
          "2.5": 2.5, "10**400": 10 ** 400, "nan": float("nan"), "dropped": DROP}


def leaves(doc, path=()):
    """Every number in ``doc`` with its path."""
    if isinstance(doc, dict):
        for k, v in doc.items():
            yield from leaves(v, (*path, k))
    elif isinstance(doc, list):
        for k, v in enumerate(doc):
            yield from leaves(v, (*path, k))
    elif isinstance(doc, (int, float)) and not isinstance(doc, bool):
        yield path, doc


def kind_of(path):
    """The path without list places, dates, hours, and the names of the ledger's lines and figures."""
    return "/".join("#" if isinstance(k, int) or re.fullmatch(r"[\d:T.+|-]+", k) or i and path[i - 1] in ("lines", "meta") else
                    k.replace("heatpump_optimizer_life_", "") for i, k in enumerate(path))


def wild(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and (not math.isfinite(value) if isinstance(value, float) else False or abs(value) > 10 ** 6) \
        or isinstance(value, float) and abs(value) > 1e6


def stage(tree, house, start):
    sys.path[:0] = [f"{tree}/tests/hastub", f"{tree}/tests", f"{tree}/custom_components"]
    import logging
    logging.disable(logging.CRITICAL)
    from harness import FakeEntry, FakeHass, FakeState
    from homeassistant.helpers import storage
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import coordinator as cm

    async def here(_hass, fn, *args, **kw):
        return fn(*args, **kw)

    async def quiet(*_a, **_k):
        return None

    solved = {}

    async def in_process(_hass, optimizer, inputs):
        """One solve for one question: most damage never reaches the solver."""
        asked = repr((inputs, optimizer.model.params, optimizer.config))
        if asked not in solved:
            solved[asked] = cm.optimize_in_process(optimizer, inputs)
        return copy.deepcopy(solved[asked])

    loads = []
    cm._await_off_loop = here
    if hasattr(cm, "optimize_in_process"):
        cm._await_optimize = in_process
    cm.HeatPumpOptimizerCoordinator._spawn = lambda self, coro, *a, **k: loads.append(coro)
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    start = datetime.fromisoformat(start)

    def lived(texts):
        loads.clear()
        storage._reset_store_disk()
        storage._DISK.update(texts)
        raised = []

        def land():
            while loads:
                try:
                    asyncio.run(loads.pop(0))
                except Exception as err:  # noqa: BLE001
                    raised.append(f"load {type(err).__name__}: {err}"[:160])

        hass, entry = FakeHass(), FakeEntry(data={**BASE, **HOUSES[house]}, entry_id="life")
        dt_util.freeze(start)
        rows = []
        try:
            coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
            coord._ctx = replace(coord._ctx, _opt_config=replace(coord._ctx._opt_config, horizon_hours=4.0))
            coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = quiet
            entry.runtime_data = coord
            land()
            for i in range(2):
                t = start + timedelta(minutes=15 * i)
                dt_util.freeze(t)
                for name, value, unit in (("indoor", 21.1 - .05 * i, "°C"), ("lower", 20.4, "°C"), ("outdoor", -2.0, "°C"), ("buffer", 37.0, "°C"), ("dhw", 47.0, "°C"),
                                          ("supply", 34.0, "°C"), ("hp_power", 1.5, "kW"), ("heat", 4.6, "kW"), ("stove_kw", 0.0, "kW"), ("pv", 0.2, "kW"),
                                          ("heat_kwh", 900.0 + 1.15 * i, "kWh"), ("hp_kwh", 300.0 + .375 * i, "kWh"), ("solar", 60.0, "W/m²"), ("cop", 3.1, None),
                                          ("fee", 0.6, "SEK/kWh"), ("export", 0.3, "SEK/kWh")):
                    hass.states.set(f"sensor.{name}", FakeState(f"{value}", last_updated=t, unit=unit))
                hass.states.set("binary_sensor.stove", FakeState("off", last_updated=t))
                for name, text, unit in (("number.freq", "41.0", "Hz"), ("number.curve", "0", None), ("number.valve", "21", "°C"), ("number.space", "21", "°C")):
                    if i == 0:
                        hass.states.set(name, FakeState(text, last_updated=t, unit=unit, attributes={"min": -10, "max": 60, "step": 0.5}))
                hass.states.set("switch.hp", FakeState("on", last_updated=t))
                hass.states.set("select.hp", FakeState("Heating", last_updated=t, attributes={"options": ["Heating", "Cooling", "Heating + DHW", "DHW (Hot Water)"]}))
                hass.states.set("weather.home", FakeState("cloudy", last_updated=t, attributes={"temperature": -2.0, "humidity": 85}))
                midnight = t.replace(hour=0, minute=0)
                coord._prices = [{"starts_at": (midnight + timedelta(hours=k)).isoformat(), "total": 1 + .3 * (k % 24 in (7, 8, 17, 18)) + .02 * (k % 24), "level": "NORMAL"} for k in range(48)]
                coord._weather_forecast = [{"datetime": (t.replace(minute=0) + timedelta(hours=k)).isoformat(), "temperature": -2.0 - .1 * k, "wind_speed": 3.0,
                                            "precipitation": 0.0, "humidity": 85.0} for k in range(48)]
                coord._solar_radiation_forecast = [60.0] * 48
                before = len(hass.services.calls)
                try:
                    data = dict(asyncio.run(coord._async_update_data()))
                except Exception as err:  # noqa: BLE001
                    raised.append(f"update {i} {type(err).__name__}: {err}"[:160])
                    data = {}
                land()
                coord.data = data
                rows.append({"data": data, "calls": [repr(c) for c in hass.services.calls[before:]],
                             "state": repr(coord._ctx._current_state).split(", "), "params": repr(coord._ctx._thermal_params).split(", ")})
            for name in ("async_shutdown", "async_flush", "async_save_all"):
                if hasattr(coord, name):
                    asyncio.run(getattr(coord, name)())
            land()
        except Exception as err:  # noqa: BLE001
            raised.append(f"start {type(err).__name__}: {err}"[:160])
        disk = {k: json.loads(v) if isinstance(v, str) else v for k, v in storage._DISK.items()}
        return json.loads(json.dumps(timeless({"rows": rows, "disk": disk}), default=repr)), raised

    return lived


def damaged(docs, path, value):
    """The files' texts with the number at ``path`` replaced (or its key taken out)."""
    store = path[0]
    doc = copy.deepcopy(docs[store])
    at = doc
    for k in path[1:-1]:
        at = at[k]
    if value is DROP:
        del at[path[-1]]
    else:
        at[path[-1]] = value
    return {k: json.dumps(doc if k == store else v) for k, v in docs.items()}


def sweep(tree, house, disk, out, part, known, start):
    lived = stage(tree, house, start)
    docs = {k: json.loads(v) for k, v in json.load(open(disk)).items()}
    last = {}
    for path, _ in leaves(docs):
        last[kind_of(path)] = path
    seen = {json.loads(line)["kind"] for name in known for line in open(name)}
    todo = [(k, p) for k, p in sorted(last.items()) if k not in seen and not k.startswith("snapshots/")]
    i, n = map(int, part.split("/"))
    texts = {k: json.dumps(v) for k, v in docs.items()}
    healthy, raised = lived(texts)
    spoken = dict(flat(healthy))
    with open(out, "w") as f:
        f.write(json.dumps({"kind": "", "what": "nothing", "raised": raised, "sum": digest(healthy), "wild": [], "changed": []}) + "\n")
        for kind, path in todo[i::n]:
            for what, value in DAMAGE.items():
                if value is DROP and isinstance(path[-1], int):
                    continue
                got, raised = lived(damaged(docs, path, value))
                changed = list(walk(healthy, got))
                odd = [(p, repr(v)[:40]) for p, _, v in changed for v in [spread(v)] if v is not None and not p.startswith("/disk/" + path[0] + "/corrupt")]
                f.write(json.dumps({"kind": kind, "path": "/".join(map(str, path)), "what": what, "raised": raised, "sum": digest(got),
                                    "wild": odd[:12], "changed": [(p, str(a)[:60], str(b)[:60]) for p, a, b in changed[:60]], "n": len(changed)}) + "\n")
        again, _ = lived(texts)
        f.write(json.dumps({"kind": "", "what": "nothing, after all the others", "raised": [], "sum": digest(again), "wild": [], "changed": [(p, str(a)[:60], str(b)[:60]) for p, a, b in list(walk(healthy, again))[:20]]}) + "\n")
    print(f"{house}: {len(todo[i::n])} kinds of stored number of {len(todo)}, {len(spoken)} leaves in a healthy answer")


def spread(value):
    """The first figure in ``value`` that is no number or beyond a million, or None."""
    if isinstance(value, (dict, list)):
        for v in value.values() if isinstance(value, dict) else value:
            if (got := spread(v)) is not None:
                return got
        return None
    return value if wild(value) else None


def flat(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from flat(v, f"{path}/{k}")
    elif isinstance(value, list):
        for k, v in enumerate(value):
            yield from flat(v, f"{path}/{k}")
    else:
        yield path, value


def digest(value):
    return hashlib.sha1(json.dumps(value, sort_keys=True).encode()).hexdigest()[:16]


def compare(one, two):
    was, now = ([json.loads(line) for line in open(p)] for p in (one, two))
    assert [(a["kind"], a["what"]) for a in was] == [(b["kind"], b["what"]) for b in now], "not the same cases"
    print("healthy the same at both ends:", was[0]["sum"] == now[0]["sum"], "| repeatable:", was[0]["sum"] == was[-1]["sum"], now[0]["sum"] == now[-1]["sum"])
    groups = collections.OrderedDict()
    for a, b in zip(was, now):
        if a["sum"] != b["sum"] or a["raised"] != b["raised"]:
            x, y = {p: v for p, _, v in a["changed"]}, {p: v for p, _, v in b["changed"]}
            gap = [f"{p} {x.get(p, 'as healthy')} -> {y.get(p, 'as healthy')}" for p in sorted(set(x) | set(y)) if x.get(p) != y.get(p)]
            groups.setdefault(a["kind"], []).append((a["what"], a["raised"], b["raised"], gap))
    for kind, rows in groups.items():
        print("DIFFERS", kind, "|", ", ".join(r[0] for r in rows))
        what, ra, rb, gap = rows[0]
        print("    raised", ra, "->", rb) if ra or rb else None
        for line in gap[:5]:
            print("    ", line[:230])
        print("     leaves", len(gap))
    for name, rows in (("base", was), ("head", now)):
        bad = [r for r in rows if r["raised"]]
        odd = [r for r in rows if r["wild"]]
        print(f"RESULT {name}: cases={len(rows)} raised={len(bad)} wild={len(odd)}")
        for r in bad[:30]:
            print("   RAISED", name, r["kind"], r["what"], r["raised"][:2])
        for r in odd[:60]:
            print("   WILD", name, r["kind"], r["what"], r["wild"][:2])
    print(f"RESULT kinds_that_differ={len(groups)} cases_that_differ={sum(map(len, groups.values()))}")


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("args", nargs="+")
    ask.add_argument("--compare", action="store_true")
    ask.add_argument("--part", default="0/1")
    ask.add_argument("--known", nargs="*", default=[])
    ask.add_argument("--start", default="2026-01-05T02:30:00+00:00")
    got = ask.parse_args()
    compare(*got.args) if got.compare else sweep(*got.args, got.part, got.known, got.start)
