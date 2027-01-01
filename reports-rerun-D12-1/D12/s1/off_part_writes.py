#!/usr/bin/env python3
"""D12.M1/M6: in duty control, does any accepted house get a write to an entity of a part its options switch off?

Metric (one line): off_writes = (house, slot) pairs written in one refresh although the slot's part is off: hot-water slots with
dhw_enabled false, the valve slot outside mixing_valve_mode smart_write.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/off_part_writes.py --shard 0/4 --out DIR
  then --report DIR. Hooks: HeatPumpOptimizerCoordinator._async_update_data and the services it calls.
Perturbation: --observe forces pump_duty_mode observe: the arbiter's off_writes must fall to 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected off_writes=68 (26 hot-water set-points, 42 circulation pumps, which the option text says are left on) and 42 under --observe. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only; tolerance 0.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plant_cycle as pc
import argparse, collections, json  # noqa: E401
from pathlib import Path
import generality_matrix as g
import slot_sweep as ss
from heatpump_optimizer import const, coordinator as cmod

HOT = ("CONF_DHW_SETPOINT_ENTITY", "CONF_VVC_PUMP_ENTITY", "CONF_DHW_DISINFECTION_SWITCH_ENTITY", "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--shard", default="0/1"), a.add_argument("--out", type=Path), a.add_argument("--report", type=Path), a.add_argument("--houses", type=Path)
    a.add_argument("--observe", action="store_true")
    a = a.parse_args()
    if a.report:
        R = [json.loads(l) for q in sorted(a.report.glob("w-*.jsonl")) for l in q.read_text().splitlines()]
        off = [(r["house"], s) for r in R for s in r["off"]]
        print(f"RESULT houses={len(R)} count\nRESULT houses_writing={sum(bool(r['writes']) for r in R)} count\nRESULT faults={sum(bool(r['faults']) for r in R)} houses\nRESULT off_writes={len(off)} count")
        print("by slot", collections.Counter(s for _h, s in off).most_common(), "of", {s: sum(s in r["could"] for r in R) for s in (*HOT, "CONF_MIXING_VALVE_WRITE_ENTITY")})
        print("written slots", collections.Counter(s for r in R for s in r["writes"]).most_common())
        print("faults", [(r["house"], r["faults"]) for r in R if r["faults"]][:10])
        return
    n, k = (int(x) for x in a.shard.split("/"))
    _axes, _t, spec = g.load_population()
    a.out.mkdir(parents=True, exist_ok=True)
    rows = json.loads(a.houses.read_text())["houses"] if a.houses else g.houses()["houses"]
    f = a.out / f"w-{n}-{k}.jsonl"
    done = {json.loads(l)["house"] for l in f.read_text().splitlines()} if f.exists() else set()
    # The plan is not what is asked here: the solve is stopped and the held action is the arbiter's own fallback row.
    cmod._await_optimize = ss.stopped
    with f.open("a") as fh:
        for i in range(n, len(rows), k):
            if i in done:
                continue
            row = {**rows[i], "operation_mode": "auto", "follow": True}
            cfg, _ = g.gate_switches_by_forms(g.house_config(row, spec))
            cfg[const.CONF_PUMP_DUTY_MODE] = "observe" if a.observe else "control"
            slot = {cfg[getattr(const, s)]: s for s in pc.SLOTS if cfg.get(getattr(const, s))}
            o = pc.drive(cfg, row, cycles=2)
            sent = sorted({slot.get((x or {}).get("entity_id"), str((x or {}).get("entity_id"))) for _d, _s, x in o.get("writes", [])})
            p = o.get("plant") or {}
            could = [s for s in HOT if not p.get("dhw") and s in slot.values()]
            if cfg.get(const.CONF_MIXING_VALVE_MODE) != "smart_write" and "CONF_MIXING_VALVE_WRITE_ENTITY" in slot.values():
                could.append("CONF_MIXING_VALVE_WRITE_ENTITY")
            fh.write(json.dumps({"house": i, "faults": [x for x in o["faults"] if "solve_failed" not in x], "writes": sent, "could": could, "off": [s for s in sent if s in could]}) + "\n"), fh.flush()


if __name__ == "__main__":
    main()
