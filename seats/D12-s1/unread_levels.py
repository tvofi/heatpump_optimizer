#!/usr/bin/env python3
"""D12.M1: the levels product_reads.py generality cannot observe, switched directly on one house.

Metric (one line): direct_moved = of those levels, how many move the solver's inputs, a published value or a service call when switched to the next
level of their axis; direct_faults = how many raise.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/unread_levels.py
Hooks: coordinator:HeatPumpOptimizerCoordinator._async_update_data (solve stopped at _await_optimize), presets:derive for the building presets.
Perturbation: the switch itself; units must NOT move the solver's inputs (unit_inputs_moved=0).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only; tolerance 0.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
import plant_cycle as pc  # first: it sets the paths
import generality_matrix as g
import level_witness as lw
import slot_sweep as ss
from heatpump_optimizer import const, coordinator as cmod, presets

UNITS = ("power_unit", "flow_unit", "temperature_unit", "energy_unit")


def main():
    lw.arm_capture()
    cmod._await_optimize = ss.stopped
    axes, _t, spec = g.load_population()
    ranges = g._flow_range_levels(spec)
    base = next(h for h in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "witness_houses.json"))) if not h.get("solve"))
    cfg0 = {k: v for k, v in base["config"].items()}
    for s in ("CONF_POWER_ENTITY", "CONF_FLOW_METER_ENTITY", "CONF_DHW_TEMP_ENTITY", "CONF_INDOOR_TEMP_ENTITY", "CONF_ENERGY_ENTITY", "CONF_HEAT_ENERGY_ENTITY"):
        cfg0[getattr(const, s)] = g._entity_id_for(s)
    cfg0[const.CONF_DHW_ENABLED] = True

    def at(axis, level):
        cfg, row = dict(cfg0), {**base["row"], **pc.UNITS, "operation_mode": "auto"}
        if axis == "tank_volume":
            cfg[const.CONF_DHW_TANK_VOLUME] = float(ranges[axis][level])
        elif axis == "house_size":
            cfg[const.CONF_HEATED_AREA], cfg[const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT] = float(ranges[axis][level]["heated_area_m2"]), float(ranges[axis][level]["heat_loss_kw_per_c"])
        elif axis in g.OPTION_AXIS_KEYS:
            cfg.update({k: level for k in g.OPTION_AXIS_KEYS[axis]}, building_preset_enabled=True)
            return presets.derive(presets.preset_from_config(cfg, cfg)), None, []
        else:
            row[axis] = level
        faults, inputs, pub, _d = ss.shot(cfg, row, cycles=1)
        return inputs, pub, faults

    moved, faults, unit_in, still = 0, 0, 0, []
    todo = [(a, l) for a in (*UNITS, "language", "operation_mode", "tank_volume", "house_size", "era", "foundation", "structure") for l in axes[a]]
    for a, l in todo:
        nxt = axes[a][(axes[a].index(l) + 1) % len(axes[a])]
        x, y = at(a, l), at(a, nxt)
        i = ss.moved(ss.flat(x[0]), ss.flat(y[0]))
        p = ss.moved(x[1] or {}, y[1] or {})
        faults += bool(x[2])
        unit_in += a in UNITS and bool(i)
        moved += bool(i or p)
        if not (i or p):
            still.append(f"{a}={l}")
    print(f"RESULT unread_levels={len(todo)} count\nRESULT direct_faults={faults} levels\nRESULT direct_moved={moved} levels\nRESULT unit_inputs_moved={unit_in} levels\nstill {still}")


if __name__ == "__main__":
    main()
