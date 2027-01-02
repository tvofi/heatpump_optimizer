"""Every kind of house the finder of D8 built (6 topologies x 28 setups), through the real coordinator and every entity.

Without a wish: one digest per cell, to compare the two trees. With a wish (the day's target + 1.5 K, no end): what the
thermostat shows, what the wish waits for, and the plan's room against the same house without it.
Stands on the finder's builder (seats/D8-s1/d8common.py on handoff-wip/finder-r13-D8-s1, put at dev/audit/rounds/round13/D8/s1)
and, as the timed wish's spike/null.py, on the solver's least work budget: every plan is rough, the same way in both trees.
Run: PYTHONPATH=tests/hastub python3 wish_cells.py OUT.json FIRST STEP [wish]     compare: python3 wish_cells.py --compare A.json B.json
"""
import json
import sys

WAY = 1.5


def compare(a, b):
    import collections
    a, b = (json.load(open(p)) for p in (a, b))
    seen, same = collections.Counter(), 0
    for cell in a:
        before, after = a[cell]["rows"], b[cell]["rows"]
        if before == after:
            same += 1
            continue
        for i, (x, y) in enumerate(zip(before, after)):
            for part in ("action", "energy"):
                if x[part] != y[part]:
                    seen[f"cycle {i}: {part}"] += 1
            p, q = ({r["unique_id"]: r for r in rows["view"]} for rows in (x, y))
            for uid in sorted(set(p) | set(q)):
                u, v = p.get(uid), q.get(uid)
                if u == v:
                    continue
                name = (u or v)["tkey"] or (u or v)["cls"]
                if u is None or v is None:
                    seen[f"{name}: only in {'the second' if u is None else 'the first'}"] += 1
                    continue
                for key in u:
                    if u[key] != v.get(key):
                        d = [k for k in set(u[key]) | set(v[key]) if u[key].get(k) != v[key].get(k)] if isinstance(u[key], dict) and isinstance(v[key], dict) else [""]
                        for k in d:
                            seen[f"{name}.{key}{'.' + k if k else ''}" + (f" {u[key].get(k)} -> {v[key].get(k)}" if key == "climate" else "")] += 1
    print(f"{len(a)} houses, {same} alike in every part")
    for what, n in sorted(seen.items()):
        print(f"  {n:4d}  {what}")


if sys.argv[1] == "--compare":
    compare(*sys.argv[2:4])
    raise SystemExit

import asyncio
sys.path.insert(0, "dev/audit/rounds/round13/D8/s1")
import d8common as d  # noqa: E402
from dataclasses import replace  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer import work  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402
from homeassistant.helpers.update_coordinator import CoordinatorEntity  # noqa: E402

if not hasattr(CoordinatorEntity, "_handle_coordinator_update"):
    CoordinatorEntity._handle_coordinator_update = lambda self: None


async def solve(_hass, optimizer, inputs, *_a, **_k):
    return optimize_in_process(optimizer, replace(inputs, limits=replace(inputs.limits, work_budget=work.LEAST_UNITS / 4)))

d.cm._await_optimize = solve
plain = lambda v: json.loads(json.dumps(v, default=str))


def rooms(coord):
    r = coord._optimization_result
    if r is None or not r.room_temp_trajectory:
        return None
    air = list(r.zone_temps.values()) if r.zone_temps else [t for t in (r.upper_temp_trajectory, r.lower_temp_trajectory) if t] or [r.room_temp_trajectory]
    return [float(np.mean(np.asarray(t, float)[32:72])) for t in air]  # hours 8 to 18 of the plan


def run(topology, toggle, wish):
    asked = {}

    def prepare(coord):
        config = getattr(coord, "_ctx", coord)._opt_config
        asked["value"] = min(config.comfort_temp_day + WAY, config.max_temp)
        asyncio.run(coord.async_turn(asked["value"]))

    got = d.run_cell(topology, toggle, prepare=prepare if wish else None)
    coord = got[-1][2]
    out = {"rooms": rooms(coord), "rows": [] if wish else [
        {"action": plain(data.get("current_action")), "energy": plain(data.get("total_energy_kwh")), "view": plain(view)} for data, view, _c in got]}
    if wish:
        climate = next(r for r in got[-1][1] if r["platform"] == "climate")
        out.update(value=asked["value"], shows=climate["climate"]["target"], asked=plain({k: v for k, v in climate["attrs"].items() if k.startswith("asked")}),
                   dhw=plain((got[-1][0].get("current_action") or {}).get("dhw_power")))
    return out


out, todo = {}, d.cells()[int(sys.argv[2])::int(sys.argv[3])]
for topology, toggle in todo:
    try:
        out[f"{topology}/{toggle}"] = run(topology, toggle, "wish" in sys.argv[4:])
    except Exception as err:  # noqa: BLE001
        import traceback
        out[f"{topology}/{toggle}"] = {"rows": [], "error": repr(err) + traceback.format_exc()[-400:]}
    print(topology, toggle, "error" if "error" in out[f"{topology}/{toggle}"] else "", flush=True)
json.dump(out, open(sys.argv[1], "w"))
