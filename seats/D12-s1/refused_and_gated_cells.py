#!/usr/bin/env python3
"""D12.M1: the pair cells the accepted houses cannot hold, and the gated slots with their features on.

Metric (one line): unnamed = rows that neither the options flow refuses by name nor the coordinator and its platforms carry without raising;
gated_faults = accepted houses that raise once room sources, a second source, scenario, fans, presence and holiday are on.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/refused_and_gated_cells.py --houses H --cells DIR
Hooks: HeatPumpOptimizerCoordinator._async_update_data (solve stopped at _await_optimize), config_flow validators.
Perturbation: --drop-price takes every price source away: every row must then refuse by name or raise UpdateFailed (raising > 0).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected unnamed=0, pairs_left=0, gated_faults=0; 165 under --drop-price. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only; tolerance 0.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plant_cycle as pc
import argparse, asyncio, collections, json  # noqa: E401
from pathlib import Path
import generality_matrix as g
import slot_sweep as ss
from pair_cells import realised
from heatpump_optimizer import const, coordinator as cmod


def keys(lv):
    s = sorted(lv.items())
    return {(x[0], x[1], y[0], y[1]) for i, x in enumerate(s) for y in s[i + 1:]}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--houses", type=Path), a.add_argument("--cells", type=Path), a.add_argument("--drop-price", action="store_true")
    a = a.parse_args()
    cmod._await_optimize = ss.stopped
    axes, tot, spec = g.load_population()
    want = g.all_expected_pairs(axes)
    ran = set()
    if a.cells:
        for q in a.cells.glob("rows-*.jsonl"):
            for l in q.read_text().splitlines():
                ran |= keys(json.loads(l)["levels"])
    print(f"RESULT pairs_on_accepted_houses={len(ran & want)} of {len(want)}")
    named, carried, bad, refused_pairs, reasons = 0, 0, [], set(), collections.Counter()
    for i, row in enumerate(g.generate_covering_array(axes)):
        cfg = g.row_to_config(row, spec)
        if a.drop_price:
            cfg.pop(const.CONF_TIBBER_TOKEN, None), cfg.pop(const.CONF_PRICE_ENTITY, None), cfg.update(price_source="entity")
        errs = asyncio.run(g.run_config_validators(cfg))
        f = [x for x in pc.drive(cfg, {**row, "operation_mode": "auto"}, cycles=1)["faults"] if "solve_failed" not in x]
        reasons.update(errs.values())
        named, carried = named + bool(errs), carried + (not f)
        if f and not errs:
            bad.append((i, f))
        refused_pairs |= keys(row)
        if f:
            reasons[f"coordinator:{f[0]}"] += 1
    rest = want - ran
    print(f"RESULT covering_rows={i + 1} count\nRESULT refused_by_name={named} rows\nRESULT carried={carried} rows\nRESULT unnamed={len(bad)} rows {bad[:5]}\nRESULT pairs_left={len(rest - refused_pairs)} of {len(rest)} not on an accepted house")
    print("rest by axis", collections.Counter(a_ for p in rest for a_ in (f"{p[0]}={p[1]}", f"{p[2]}={p[3]}")).most_common(6))
    print("reasons", reasons.most_common())
    rows = json.loads(a.houses.read_text())["houses"]
    gated, act = [], collections.Counter()
    for i, row in enumerate(rows):
        r = {**row, "operation_mode": "auto", "acting": True, "follow": True}
        cfg, _ = g.gate_switches_by_forms(g.house_config(r, spec))
        c = {**cfg, **pc.FEATURES}
        e = asyncio.run(g.run_config_validators(c))
        if const.CONF_HYBRID_SOURCE_ENABLED in e:
            c.pop(const.CONF_HYBRID_SOURCE_ENABLED)
        for k in [k for k in asyncio.run(g.run_config_validators(c)) if k in c and k not in cfg]:
            c.pop(k)
        c = {**c, **({} if not a.drop_price else {"price_source": "entity", "price_entity": None})}
        f = [x for x in pc.drive({k: v for k, v in c.items() if v is not None}, r, cycles=2)["faults"] if "solve_failed" not in x]
        act["hybrid"] += bool(c.get("hybrid_source_enabled"))
        act["room_a"] += bool(c.get("room_source_a_kind"))
        if f:
            gated.append((i, f))
    print(f"RESULT gated_houses={len(rows)} count {dict(act)}\nRESULT gated_faults={len(gated)} houses {gated[:5]}")


if __name__ == "__main__":
    main()
