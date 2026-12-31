#!/usr/bin/env python3
"""D12.M1 / D12.M6: every level and pair cell on a plant the options flow accepts, through the real coordinator.

Metric (one line): fail_count = houses whose coordinator cycles or platforms raise, publish no plan without naming why, publish a
non-finite value, plan hardware the config omits, or change the plan when only the sensors' units change.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/pair_cells.py --shard 0/4 --out DIR
  then                  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/pair_cells.py --report DIR
Hooks: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data.
Perturbation: --drop omits one sensor, hot water, wood, solar power or a zone (arms drop_*): moved must be > 0 for each.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Counts only; tolerance 0. Rows already in DIR are skipped.
"""
import sys, os  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plant_cycle as pc
import argparse, collections, json, resource, time  # noqa: E401
from pathlib import Path
import generality_matrix as g
from heatpump_optimizer import const, grid_fee

WOOD = ("CONF_WOOD_TANK_TOP_ENTITY", "CONF_WOOD_TANK_BOTTOM_ENTITY")
SENSORS = ("CONF_INDOOR_TEMP_ENTITY", "CONF_OUTDOOR_TEMP_ENTITY", "CONF_DHW_TEMP_ENTITY", "CONF_BUFFER_TANK_TEMP_ENTITY", "CONF_POWER_ENTITY",
           "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY", "CONF_LOWER_FLOOR_TEMP_ENTITY", "CONF_FLOW_METER_ENTITY")


def realised(row, cfg, axes):
    """The level cells the FINAL config carries, so a day or a dropped switch never credits a level it removed."""
    lv = {a: row[a] for a in axes if a in row}
    lv["grid_fee_mode"] = cfg[const.CONF_GRID_FEE_MODE]
    for a, keys in g.OPTION_AXIS_KEYS.items():
        if a not in ("combi_tank", "grid_fee_mode") and any(cfg.get(k) != lv[a] for k in keys):
            del lv[a]
    for a in axes:
        if a.startswith("CONF_"):
            lv[a] = "present" if cfg.get(getattr(const, a)) else "absent"
    return lv


def valid(cfg):
    import asyncio
    cfg, _ = g.gate_switches_by_forms(cfg)
    return cfg, asyncio.run(g.run_config_validators(cfg))


def arms(row, cfg, spec):
    """(name, row, config, dropped slots, whether the plant has the part)."""
    yield "base", row, cfg, (), True
    if row["operation_mode"] not in ("auto", "economy"):
        yield "auto", {**row, "operation_mode": "auto"}, cfg, (), True
    solve = row if row["operation_mode"] in ("auto", "economy") else {**row, "operation_mode": "auto"}
    yield "units", {**solve, **pc.UNITS}, cfg, (), True
    s = next((n for n in SENSORS if cfg.get(getattr(const, n))), None)
    if s:
        c = dict(cfg)
        c.pop(getattr(const, s))
        yield f"drop_sensor:{s}", solve, c, (), True
    if cfg.get(const.CONF_DHW_ENABLED):
        c = {k: v for k, v in cfg.items() if k != const.CONF_COMBI_STORE}
        yield "drop_dhw", solve, {**c, const.CONF_DHW_ENABLED: False}, (), True
    if any(cfg.get(getattr(const, w)) for w in WOOD):
        c = {k: v for k, v in cfg.items() if k not in {getattr(const, w) for w in WOOD}}
        yield "drop_wood", solve, c, (), True
    if cfg.get(const.CONF_PV_ENABLED):
        yield "drop_pv", solve, {**cfg, const.CONF_PV_ENABLED: False}, (), True
    if cfg.get(const.CONF_TWO_ZONE_MODE) == const.TWO_ZONE_MODE_ON:
        yield "drop_zone", solve, {**{k: v for k, v in cfg.items() if k not in g.TWO_ZONE_KEYS}, const.CONF_TWO_ZONE_MODE: "off",
                                   const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "indoor"}, (), True


def run(i, row, spec, axes):
    cfg, _ = g.gate_switches_by_forms(g.house_config(row, spec))
    rec = {"house": i, "levels": realised(row, cfg, axes), "arms": {}}
    ref = None
    for name, r, c, drop, _ in arms(row, cfg, spec):
        c, errs = valid(c) if name.startswith("drop_") else (c, {})
        o = pc.drive(c, r, cycles=2, drop=drop, keep=True)
        o.pop("coord", None), o.pop("data", None)
        pub = o.pop("pub", {})
        o["accepted"] = not errs
        if name in ("base", "auto") and o["steps"]:
            ref = (o, pub)
        if ref and name not in ("base", "auto"):
            o["pub_moved"] = sum(1 for k in set(pub) | set(ref[1]) if json.dumps(pub.get(k), default=str) != json.dumps(ref[1].get(k), default=str))
            o["plan_moved"] = [round(o[k] - ref[0][k], 3) for k in ("space", "dhw")]
            if name == "units" and (abs(o["plan_moved"][0]) > 0.05 or abs(o["plan_moved"][1]) > 0.05):
                o["faults"].append("units-move-the-plan")
        rec["arms"][name] = o
    return rec


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--shard", default="0/1"), a.add_argument("--out", type=Path), a.add_argument("--report", type=Path)
    a.add_argument("--houses", type=Path)
    a = a.parse_args()
    if a.report:
        return report(a.report)
    n, k = (int(x) for x in a.shard.split("/"))
    axes, _t, spec = g.load_population()
    a.out.mkdir(parents=True, exist_ok=True)
    cache = a.houses or a.out / "houses.json"
    rows = json.loads(cache.read_text())["houses"] if cache.exists() else g.houses()["houses"]
    f = a.out / f"rows-{n}-{k}.jsonl"
    done = {json.loads(l)["house"] for q in a.out.glob("rows-*.jsonl") for l in q.read_text().splitlines()}
    with f.open("a") as fh:
        for i in range(n, len(rows), k):
            if i in done:
                continue
            t = time.time()
            rec = run(i, rows[i], spec, axes)
            fh.write(json.dumps(rec, default=str) + "\n"), fh.flush()
            print("cell", i, f"{time.time() - t:.1f}s", {m: o["faults"] for m, o in rec["arms"].items() if o["faults"]}, flush=True)


def report(d):
    recs = [json.loads(l) for q in sorted(d.glob("rows-*.jsonl")) for l in q.read_text().splitlines()]
    axes, tot, _ = g.load_population()
    want = g.all_expected_pairs(axes)
    lv, pr = set(), set()
    for r in recs:
        s = sorted(r["levels"].items())
        lv |= set(s)
        pr |= {(x[0], x[1], y[0], y[1]) for i, x in enumerate(s) for y in s[i + 1:]}
    miss = want - pr
    faults = collections.Counter(f"{m.split(':')[0]}:{f}" for r in recs for m, o in r["arms"].items() for f in o["faults"])
    print(f"RESULT houses={len(recs)} count\nRESULT levels={len(lv)} of {tot['LEVELS']}\nRESULT pairs={len(pr & want)} of {tot['PAIRS']}")
    print(f"RESULT pairs_missing_slab_shunt={sum('slab_shunt' in p for p in miss)} count\nRESULT pairs_missing_other={sum('slab_shunt' not in p for p in miss)} count")
    for p in sorted(p for p in miss if "slab_shunt" not in p)[:60]:
        print("missing", p)
    print(f"RESULT fail_count={sum(any(o['faults'] for m, o in r['arms'].items() if m in ('base', 'auto', 'units')) for r in recs)} houses")
    for k, v in faults.most_common():
        print("fault", v, k)
    for arm in ("drop_sensor", "drop_dhw", "drop_wood", "drop_pv", "drop_zone"):
        os_ = [o for r in recs for m, o in r["arms"].items() if m.split(":")[0] == arm and "pub_moved" in o]
        print(f"RESULT {arm}_houses={len(os_)} moved={sum(bool(o['pub_moved']) for o in os_)} plan_moved={sum(any(abs(x) > 1e-3 for x in o['plan_moved']) for o in os_)}")
    print(f"RESULT thread_factor=1.00 (pinned)\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")


if __name__ == "__main__":
    main()
