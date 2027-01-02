"""The set-up matrix through the real coordinator and every entity: one zone, two zones, three room groups (a bath kept warm, an
office set back deep); each with no valve, a valve set by hand to 21, a valve this integration writes; with and without tank and second source.

Run from a tree's root: PYTHONPATH=tests/hastub python3 matrix.py OUT.json i/n ARM   ARM: null | stored | up | down | room | same
  null     nothing asked, as configured; stored: nothing asked, v12.0.0's option target_temperature 24 and its boost file on the disk
  up       1.5 K more than the day's 21, until 22:00, asked at 16:00; down: 1.5 K less; same: 21 until 22:00 at a shown 21
  room     1.5 K more in the first room alone
compare: python3 matrix.py --null A.json B.json   |   python3 matrix.py --wish NULL.json ARM.json
The solver's work budget is BUDGET times the product's least one, set in units and not in seconds, so two runs are comparable bit by bit.
"""
import hashlib, json, os, sys


def diff(u, v, path=""):
    if isinstance(u, dict) and isinstance(v, dict):
        return [d for k in sorted(set(u) | set(v), key=str) for d in diff(u.get(k), v.get(k), f"{path}.{k}")]
    return [] if u == v else [f"{path} {str(u)[:40]} -> {str(v)[:40]}"]


if sys.argv[1] == "--null":
    import collections
    a, b = ({k: v for p in q.split(",") for k, v in json.load(open(p)).items()} for q in sys.argv[2:4])
    plans, seen = 0, collections.Counter()
    for k in a:
        if "error" in a[k] or "error" in b[k]:
            print("ERROR", k, a[k].get("error"), b[k].get("error")); continue
        plans += a[k]["plan"] == b[k]["plan"] and a[k]["action"] == b[k]["action"]
        if a[k]["plan"] != b[k]["plan"]: print("PLAN MOVED", k)
        seen.update("notice " + str(d) for d in diff(a[k]["notices"], b[k]["notices"]))
        x, y = ({r["unique_id"]: r for r in t[k]["view"]} for t in (a, b))
        for uid in sorted(set(x) | set(y)):
            if uid not in x or uid not in y: seen[f"{uid}: only in {'the second' if uid not in x else 'the first'}"] += 1; continue
            seen.update(f"{uid}{d}" for d in diff(x[uid], y[uid]))
    print(f"{len(a)} houses, plan and action the same to the byte in {plans}")
    for w, n in sorted(seen.items()): print(f"  {n:3d}  {w}")
    raise SystemExit
if sys.argv[1] == "--wish":
    a, b = ({k: v for p in q.split(",") for k, v in json.load(open(p)).items()} for q in sys.argv[2:4])
    for k in b:
        x, y = a[k], b[k]
        if "error" in y: print("ERROR", k, y["error"][-300:]); continue
        f = lambda v: "/".join(f"{t:.2f}" for t in v)
        s = y["asked"]
        print(f"{k:28s} 19-22h {f(x['evening'])} -> {f(y['evening'])} | peak meanwhile {f(x['peak'])} -> {f(y['peak'])} | hours over its warmest {f(x['over'])} -> {f(y['over'])} | cost {y['cost'] - x['cost']:+.1f} on {x['cost']:.0f} | saving {x['saved']:.0f} -> {y['saved']:.0f} | tank low {y['tank'] - x['tank']:+.2f} | valve {y['valve']} | asked {s.get('asked_temperature')} stop {s.get('asked_stopped_room')} {s.get('asked_stopped_at')} by {s.get('asked_stopped_by')} {s.get('asked_stopped_max')} over {s.get('asked_over')} there {str(s.get('asked_reached_at'))[11:16]} late {s.get('asked_late')}")
    raise SystemExit

import asyncio
sys.path.insert(0, "dev/audit/rounds/round13/D8/s1")
import d8common as d
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
from heatpump_optimizer.optimizer import optimize_in_process
from heatpump_optimizer import zone_groups as zg
try:
    from heatpump_optimizer import thermostat
except ImportError:
    thermostat = None
from homeassistant.helpers import storage
from homeassistant.helpers.update_coordinator import CoordinatorEntity
if not hasattr(CoordinatorEntity, "_handle_coordinator_update"):
    CoordinatorEntity._handle_coordinator_update = lambda self: None


from heatpump_optimizer import work
UNITS = float(os.environ.get("BUDGET", 1)) * work.LEAST_UNITS  # unlimited, one house of the 36 never gives the same plan twice, on either tree


async def solve(_hass, optimizer, inputs, *_a, **_k):
    return optimize_in_process(optimizer, replace(inputs, limits=replace(inputs.limits, work_budget=UNITS)))

d.cm._await_optimize = solve
d.T0 = datetime(2026, 1, 15, 15, 30, tzinfo=timezone.utc)
ROOMS = {"zone_groups": zg.serialize_zone_groups([
    zg.ZoneGroupSpec("z0", "Living", emitter_share=0.5, comfort_min_c=17.0, comfort_day_c=21.0, comfort_night_c=19.5, comfort_max_c=25.0),
    zg.ZoneGroupSpec("z1", "Office", emitter_share=0.3, comfort_min_c=16.0, comfort_day_c=21.0, comfort_night_c=17.0, comfort_max_c=25.0),
    zg.ZoneGroupSpec("z2", "Bath", emitter_share=0.2, comfort_min_c=18.0, comfort_day_c=22.0, comfort_night_c=22.0, comfort_max_c=26.0)])}
import os
_even = {"zone_groups": zg.serialize_zone_groups([replace(g, ua_share=3 * g.emitter_share, area_share=3 * g.emitter_share, solar_share=3 * g.emitter_share,
                                                          thermal_mass_kwh_per_k=12 * g.emitter_share) for g in zg.deserialize_zone_groups(ROOMS["zone_groups"])])}
ZONES = {"rooms": ROOMS, "even": _even} if os.environ.get("ROOMS") else {"one": {}, "two": d.ZONE, "rooms": ROOMS}
if os.environ.get("ROOMS") == "soft":  # the refused shape: a wish of the house moves the rooms' targets, and no floor
    from heatpump_optimizer import comfort_floor as cf
    _as, _floor = cf.Asked.beside, cf.Asked.floor
    from heatpump_optimizer import optimizer as O
    _bounds = O.OptimizationConfig.get_temp_bounds
    def soft(self, hour, when=None):
        return self.scheduled_bounds(hour, when) if self.house is not None and self.asked_as[:1] and self.asked_as[0] not in self.asked else _bounds(self, hour, when)
    O.OptimizationConfig.get_temp_bounds = soft
VALVES = {"": {}, "+hand": {"mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "mixing_valve_target": 21.0},
          "+written": {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "buffer_tank_volume": 500.0, "mixing_valve_target": 21.0}}
TANK = {"": {}, "+tank": d.DHW}
SOURCE = {"": {}, "+source": {"hybrid_source_enabled": True, "hybrid_source_cost": 0.9, "hybrid_source_capacity_kw": 10.0, "hybrid_source_availability_entity": "binary_sensor.boiler"}}
HOUSES = {z + v + t + s: {**ZONES[z], **VALVES[v], **TANK[t], **SOURCE[s]} for z in ZONES for v in VALVES for t in TANK for s in SOURCE}
BASE = {"comfort_temp_day": 21.0, "comfort_temp_night": 19.5, "max_temperature": 25.0, "day_start_hour": 7, "day_end_hour": 22, "two_zone_mode": "off"}
plain = lambda v: json.loads(json.dumps(v, default=str))
TEN = datetime(2026, 1, 15, 22, tzinfo=timezone.utc)


def run(extra, arm):
    storage._DISK.clear()
    cfg = {**BASE, **extra}
    if arm == "stored":
        cfg["target_temperature"] = 24.0

    def prepare(coord):
        if arm in ("null", "stored"):
            return
        place, by = ("house", {"up": 1.5, "down": -1.5, "same": 0.0, "room": 1.5}[arm])
        if arm == "room" and "zone_groups" in extra:
            from heatpump_optimizer.zone_groups import zone_place
            place = zone_place("z0")
        asyncio.run(thermostat.turn(coord, 21.0 + by, place, until=TEN.isoformat()))

    hold = d.build
    def build(*a, **k):
        hass, entry, coord = hold(*a, **k)
        hass.states.set("binary_sensor.boiler", d.plain_state("binary_sensor.boiler", "on", d.T0))
        hass.states.set("number.valve", d.FakeState("21", last_updated=d.T0, unit="°C"))
        if arm == "stored":  # v12.0.0's own file: a block that has ended, and the settling tail's sum
            doc = {"block_space": {"until": (d.T0 - timedelta(hours=3)).isoformat()}, "ignore_extheat_block": True}
            storage._DISK[f"heatpump_optimizer_{entry.entry_id}_boost"] = json.dumps(doc) if not isinstance(next(iter(storage._DISK.values()), ""), dict) else doc
        return hass, entry, coord
    d.build = build
    try:
        got = d.run_cell("coord_minimal", "none", extra_config=cfg, prepare=prepare, cycles=1)
    finally:
        d.build = hold
    data, view, coord = got[-1]
    r = coord._optimization_result
    air = [np.asarray(t, float) for t in (r.zone_temps.values() if r.zone_temps else [t for t in (r.upper_temp_trajectory, r.lower_temp_trajectory) if t] or [r.room_temp_trajectory])]
    when = [t.timestamp() for t in r.timestamps]
    at = [i for i, t in enumerate(when) if TEN.timestamp() - 3 * 3600 <= t < TEN.timestamp()]
    lasts = [i for i, t in enumerate(when) if t < TEN.timestamp()]
    tops = [25.0, 25.0, 26.0][:len(air)]
    climate = next(v for v in view if v["platform"] == "climate")
    plan = b"".join(np.asarray(getattr(r, n), float).tobytes() for n in ("power_schedule", "room_temp_trajectory", "dhw_power_schedule", "dhw_temp_trajectory") if getattr(r, n, None))
    for v in view:  # the solver's own clock
        for k in [k for k in (v["attrs"] or {}) if "_ms" in k or "seconds" in k or "duration" in k]: v["attrs"].pop(k)
    return {"plan": hashlib.sha256(plan).hexdigest(), "action": plain(data.get("current_action")), "view": plain(view),
            "evening": [float(t[at].mean()) for t in air], "cost": r.predicted_cost, "saved": r.predicted_savings,
            "tank": float(min(r.dhw_temp_trajectory)) if r.dhw_temp_trajectory else 0.0,
            "top": [float(t.max()) for t in air], "over": [float((t[:len(when)] > m + 0.05).sum() / 4) for t, m in zip(air, tops)],
            "peak": [float(t[lasts].max()) for t in air], "valve": (data.get("current_action") or {}).get("valve_target"), "asked": plain({k: v for k, v in climate["attrs"].items() if k.startswith("asked")}),
            "notices": sorted(map(str, getattr(coord.hass, "issues", {}) or {}))}


if __name__ == "__main__":
    i, n = map(int, sys.argv[2].split("/")); out = {}
    for name in [h for h in HOUSES if os.environ.get("ONLY", "") in h][i::n]:
        try:
            out[name] = run(HOUSES[name], sys.argv[3])
        except Exception as err:  # noqa: BLE001
            import traceback
            out[name] = {"error": repr(err) + traceback.format_exc()[-600:]}
        print(name, out[name].get("error", "")[-400:], flush=True)
        json.dump(out, open(sys.argv[1], "w"))
