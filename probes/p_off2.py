"""Slots of a function that is off, or of a thing the house has not: is a dead one named, and does its value reach anything? No solve.

Arg: the tree. Two cycles of ``_update_current_state`` half an hour apart; then the plan's own config, house and inputs
(``_solve_record``) and the published data. The slot is live, then dead, then live at another value, then not configured at all.
"""
import dataclasses
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_table as t  # noqa: E402
import p_off as o  # noqa: E402
import asyncio  # noqa: E402
from datetime import timedelta  # noqa: E402
from unittest import mock  # noqa: E402
import numpy as np  # noqa: E402
from harness import FakeEntry, FakeState  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

cm, rig, c = t.cmod, t.rig, o.c
HALF = timedelta(minutes=30)


def leaves(x, path="", out=None):
    out = {} if out is None else out
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        for f in dataclasses.fields(x):
            if not f.name.endswith(("_cache", "_memo")) and f.name != "raw":
                leaves(getattr(x, f.name), f"{path}.{f.name}", out)
    elif isinstance(x, dict):
        for k in sorted(x, key=str):
            leaves(x[k], f"{path}.{k}", out)
    else:
        out[path] = repr(x.tolist() if isinstance(x, np.ndarray) else getattr(x, "__dict__", x))
    return out


def house(settings, without, override):
    """Two cycles; ``override`` {slot: value, None = unavailable, "gone" = not configured}."""
    storage._reset_store_disk()
    t.inp_reset()
    rows = {k: v for k, v in t.K.items() if k not in without and override.get(k) != "gone"}
    options = {**t.FEATURES, **{k: row[0] for k, row in rows.items()}, **settings}
    entry = FakeEntry(data=dict(rig.BASE_DATA), options=options, entry_id="off")
    values = {k: override.get(k, row[1]) for k, row in rows.items()}

    def at(now):
        out = {rows[k][0]: FakeState("unavailable" if v is None else v, attributes=t.attrs(rows[k][0], rows[k][2]), last_updated=now, last_reported=now) for k, v in values.items()}
        for eid, temp in (("climate.r1", 21.0), ("climate.r2", 20.5)):
            out[eid] = FakeState("heat", attributes={"current_temperature": temp, "temperature": 21.0, "hvac_action": "idle"}, last_updated=now, last_reported=now)
        return out

    with mock.patch.object(rig, "BASE_STATES", {}):
        hass, coord = rig.build_coord(entry, at(t.NOW))

    async def run():
        for i in range(2):
            now = t.NOW + HALF * i
            dt_util.freeze(now)
            for eid, state in at(now).items():
                hass.states.set(eid, state)
            await coord._update_current_state()
        return now

    now = asyncio.run(run())
    dt_util.freeze(now)
    record = coord._solve_record(cm.plan_step_start(now), coord._forecast_arrays(now))
    plan = {}
    for name in ("config", "params", "inputs"):
        leaves(getattr(record, name), name, plan)
    return plan, leaves(coord._build_data_dict(), "data"), {p["input"]: p["problem"] for p in coord._input_health.details()}


ECHO = ("data.input_", "data.problem_", "data.stale_", "data.measured", "data.setup", "data.slots", "data.readings", "data.topology")


def moved(a, b):
    return {k: (a.get(k, "-"), b.get(k, "-")) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k) and not k.startswith(ECHO)}


def show(d, n=4):
    return f"{len(d)} [" + "; ".join(f"{k} {str(v[0])[:22]} -> {str(v[1])[:22]}" for k, v in list(d.items())[:n]) + "]"


def main():
    for what, settings, without, slots in o.HOUSES:
        try:
            live = house(settings, without, {})
        except Exception as err:  # noqa: BLE001
            print(f"{what}: RAISED {type(err).__name__}: {str(err)[:200]}", flush=True)
            continue
        print(f"== {what}: named with all live {live[2]}", flush=True)
        for key in slots:
            if key in without or key not in t.K:
                continue
            try:
                dead, other, gone = (house(settings, without, {key: v}) for v in (None, o.OTHER[key], "gone"))
            except Exception as err:  # noqa: BLE001
                print(f"   {key}: RAISED {type(err).__name__}: {str(err)[:200]}", flush=True)
                continue
            print(f"   {key}: dead -> named {dead[2].get(key)}; plan moved by: another value {show(moved(live[0], other[0]))}, dead {show(moved(live[0], dead[0]))}, "
                  f"not configured {show(moved(live[0], gone[0]), 2)}; shown moved by another value {show(moved(live[1], other[1]))}", flush=True)


if __name__ == "__main__":
    main()
