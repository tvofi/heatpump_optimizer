#!/usr/bin/env python3
"""D9 round 12 slice 2 -- payload bytes per cycle and per day.

Metric: JSON bytes (json.dumps(..., default=str, separators=(",", ":")) as the
recorder serialises) of `HeatPumpOptimizerCoordinator._build_data_dict`'s
returned dict, and of every entity's `extra_state_attributes`
(`python3 tools/audit/enumerate.py d9-attributes`), split into recorded and
unrecorded by Home Assistant's rule: the entity class's `_unrecorded_attributes`
(plain class lookup, no MRO merge) | the platform's component set
(sensor: {"options"}; climate: its capability set). Per day = sum over cycles
of the recorded attribute bytes of every entity whose recorded attribute set
changed since the previous cycle (the recorder deduplicates identical sets),
scaled to 144 cycles/day (10 min, the shortest accepted interval).
Key: the bytes of the attributes the entity property delivers.
Entities come through each platform's real async_setup_entry against the real
coordinator after real cycles.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D9/payload.py \
        [--config all_features] [--cycles 12] [--arm clean|unexclude_plan|inflate]
Arms: unexclude_plan clears SpaceHeatingPlanSensor._unrecorded_attributes
(recorded bytes must rise); inflate appends 20 kB to one attribute of
ScheduleSensor (its row must breach 16384).
Baseline 20d2f3a9e5; linux container. Expected: see SUMMARY.md of r12pre/find/D9-k2.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d9drive  # noqa: E402

import argparse  # noqa: E402
import asyncio  # noqa: E402
import importlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402

from harness import FakeHass  # noqa: E402

SENSOR_COMP = frozenset({"options"})
CLIMATE_COMP = frozenset({"hvac_modes", "fan_modes", "preset_modes", "swing_modes",
                          "swing_horizontal_modes", "min_temp", "max_temp", "min_humidity",
                          "max_humidity", "target_temp_step"})
COMP = {"sensor": SENSOR_COMP, "climate": CLIMATE_COMP}


def jb(o):
    return len(json.dumps(o, default=str, separators=(",", ":")).encode())


def universe():
    out = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d9-attributes"],
                         capture_output=True, text=True, check=True).stdout.splitlines()
    return {l.split()[1]: l.split()[0] for l in out if l.strip()}


async def entities(drive):
    ents = []
    for plat in ("sensor", "binary_sensor", "button", "climate", "switch", "datetime"):
        mod = importlib.import_module(f"heatpump_optimizer.{plat}")
        added = []

        def add(es, *_a, **_k):
            for e in es:
                e.hass = drive.hass
                added.append(e)
        drive.entry.runtime_data = drive.coord
        await mod.async_setup_entry(drive.hass, drive.entry, add)
        ents += [(plat, e) for e in added]
    return ents


def attrs(e):
    if not any("extra_state_attributes" in vars(c) or "_attr_extra_state_attributes" in vars(c)
               for c in type(e).__mro__ if c.__module__.startswith("heatpump_optimizer")):
        return {}  # no attributes of its own: the stub's base has none
    try:
        a = e.extra_state_attributes
    except Exception as exc:  # noqa: BLE001
        return {"__error__": repr(exc)}
    return dict(a or {})


def split(plat, e, a):
    unrec = frozenset(getattr(type(e), "_unrecorded_attributes", frozenset())) | COMP.get(plat, frozenset())
    rec = {k: v for k, v in a.items() if k not in unrec}
    return rec, {k: v for k, v in a.items() if k in unrec}


def owner(e, uni):
    for c in type(e).__mro__:
        if c.__name__ in uni and ("extra_state_attributes" in vars(c) or "_attr_extra_state_attributes" in vars(c)):
            return c.__name__
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="all_features")
    ap.add_argument("--cycles", type=int, default=12)
    ap.add_argument("--arm", default="clean", choices=("clean", "unexclude_plan", "inflate"))
    ap.add_argument("--extra", default="{}", help="JSON config overrides")
    ap.add_argument("--rows", action="store_true", help="print every entity row")
    ap.add_argument("--listeners", action="store_true",
                    help="also count every coordinator.async_update_listeners call as a state write")
    a = ap.parse_args()
    uni = universe()
    from heatpump_optimizer import sensor as S
    if a.arm == "unexclude_plan":
        S.SpaceHeatingPlanSensor._unrecorded_attributes = frozenset()
    if a.arm == "inflate":
        orig = S.ScheduleSensor.extra_state_attributes.fget

        def big(self):
            d = dict(orig(self) or {})
            d["pad"] = "x" * 20000
            return d
        S.ScheduleSensor.extra_state_attributes = property(big)
    d = d9drive.Drive(a.config, extra=json.loads(a.extra))
    rows = {}
    prev = {}
    changed_bytes = []
    data_bytes = []
    seen_owners = set()

    async def go():
        await d.start()
        ents = None
        for c in range(a.cycles):
            data = await d.step_once()
            data_bytes.append(jb(data))
            if ents is None:
                ents = await entities(d)
            cb = 0
            for plat, e in ents:
                own = owner(e, uni)
                if own:
                    seen_owners.add(own)
                at = attrs(e)
                rec, unrec = split(plat, e, at)
                key = f"{plat}:{type(e).__name__}:{getattr(e, '_attr_unique_id', id(e))}"
                rb = jb(rec) if rec else 0
                ub = jb(unrec) if unrec else 0
                r = rows.setdefault(key, {"owner": own, "rec_max": 0, "unrec_max": 0,
                                          "changes": 0, "top": ""})
                if rb > r["rec_max"]:
                    r["rec_max"] = rb
                    r["top"] = ",".join(f"{k}:{jb(v)}" for k, v in sorted(
                        rec.items(), key=lambda kv: -jb(kv[1]))[:4])
                r["unrec_max"] = max(r["unrec_max"], ub)
                if c > 0 and rec != prev.get(key):
                    r["changes"] += 1
                    cb += rb
                prev[key] = rec
            if c > 0:
                changed_bytes.append(cb)
    lst = {"calls": 0, "writes_changed": 0, "bytes": 0, "prev": {}, "ents": None, "per_cycle": []}

    def snap(tag):
        if lst["ents"] is None:
            return
        lst["calls"] += 1
        for plat, e in lst["ents"]:
            rec, _ = split(plat, e, attrs(e))
            key = f"{plat}:{type(e).__name__}:{getattr(e, '_attr_unique_id', id(e))}"
            if key in lst["prev"] and rec != lst["prev"][key]:
                lst["writes_changed"] += 1
                lst["bytes"] += jb(rec)
            lst["prev"][key] = rec

    if a.listeners:
        orig_ul = type(d.coord).async_update_listeners

        def ul(self, *x, **k):
            snap("listener")
            return orig_ul(self, *x, **k)
        type(d.coord).async_update_listeners = ul

        async def go():  # noqa: F811
            await d.start()
            for c in range(a.cycles):
                b0 = lst["bytes"]
                data = await d.step_once()
                data_bytes.append(jb(data))
                if lst["ents"] is None:
                    lst["ents"] = await entities(d)
                snap("publish")  # the DataUpdateCoordinator's own post-refresh update
                if c > 1:
                    lst["per_cycle"].append(lst["bytes"] - b0)
                    changed_bytes.append(lst["bytes"] - b0)
    asyncio.run(go())
    d.close()
    if a.listeners:
        print(f"RESULT listener_snapshots={lst['calls']} changed_writes={lst['writes_changed']} "
              f"listener_changed_b_per_cycle={sum(lst['per_cycle']) / max(1, len(lst['per_cycle'])):.0f}")
        print(f"RESULT listener_recorded_b_per_day={144 * sum(lst['per_cycle']) / max(1, len(lst['per_cycle'])):.0f}")
        for k in ("rows",):
            pass
    print(f"# config={a.config} arm={a.arm} cycles={a.cycles}")
    print(f"RESULT data_dict_bytes_max={max(data_bytes)} mean={sum(data_bytes)//len(data_bytes)}")
    print(f"RESULT entities={len(rows)} attr_universe={len(uni)} owners_examined={len(seen_owners)}")
    for own in sorted(set(uni) - seen_owners):
        print(f"RESULT not_reached {own} {uni[own]}")
    breach = 0
    for k, r in sorted(rows.items(), key=lambda kv: -kv[1]["rec_max"]):
        over = r["rec_max"] > 16384
        breach += over
        if a.rows or over or r["rec_max"] > 2000:
            print(f"RESULT row {k} owner={r['owner']} recorded_b={r['rec_max']} "
                  f"unrecorded_b={r['unrec_max']} changes={r['changes']}/{a.cycles - 1}"
                  f"{' OVER_16384' if over else ''} top={r['top']}")
    per_cycle = sum(changed_bytes) / max(1, len(changed_bytes))
    print(f"RESULT recorded_changed_b_per_cycle={per_cycle:.0f}")
    print(f"RESULT recorded_b_per_day={per_cycle * 144:.0f} (B6 budget 5000000)")
    print(f"RESULT recorded_total_b_per_cycle_if_all_change={sum(r['rec_max'] for r in rows.values())}")
    print(f"RESULT unrecorded_total_b={sum(r['unrec_max'] for r in rows.values())}")
    print(f"RESULT entities_over_16384={breach}")
    d9drive.footer()


if __name__ == "__main__":
    main()
