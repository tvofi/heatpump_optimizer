#!/usr/bin/env python3
"""D12-s1: a house whose hot water is switched OFF in the options is still told its hot-water set-point is too low, and Fix raises it.

Metric (one line): raised = houses with dhw_enabled off and a mapped dhw_setpoint_entity at 45 degC for which one coordinator refresh leaves the
repair dhw_setpoint_below_disinfection up; fix_writes = of those, how many a press of the repair's Fix sends a set-point write for.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/dhw_off_repair.py
  whole population:     python3 tests/generality_matrix.py --emit-houses H, then the same command with --houses H
Expected: raised=8 of 8, fix_writes=8, perturbed_raised=0, null_high_raised=0, null_unmapped_raised=0, control_on_raised=8 (tolerance 0);
with --houses: population_raised=26 of 26 at 35 degC (--at 52: 0, above those houses' floor), 0 perturbed.
Hooks: heatpump_optimizer.setpoint_check:_dhw, through HeatPumpOptimizerCoordinator._async_update_data; repairs:DhwSetpointRepairFlow.async_step_confirm.
Keyed on the repair standing in the issue registry and on the service call sent, not on an input.
Perturbation (in memory): _dhw is given no set-point entity where params.dhw_enabled is false (its siblings _dhw_start and _dhw_maximum have that guard).
Null controls: the entity at 65 degC; no entity mapped. Hot water on raises as intended.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only; the solve is stopped after its inputs.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plant_cycle as pc
import argparse, asyncio, itertools, json, resource, time  # noqa: E401
from unittest import mock
import generality_matrix as g
import slot_sweep as ss
from dhw_off_writes import BASE, MODES, ROWS, SP, SPACE
from heatpump_optimizer import coordinator as cmod, repairs, setpoint_check

REAL = setpoint_check._dhw
KEY = "dhw_setpoint_entity"


def guarded(hass, config, params, *a, **k):
    return REAL(hass, config if params.dhw_enabled else {**config, KEY: None}, params, *a, **k)


def standing(cfg, row, at=45.0):
    """The repair after one refresh, and what its Fix sends."""
    with mock.patch.dict(pc.SLOTS, {"CONF_DHW_SETPOINT_ENTITY": (pc.T, at)}):
        o = pc.drive(cfg, {**row, "operation_mode": "auto"}, cycles=1, keep=True)
    faults = [f for f in o["faults"] if not f.startswith("refused:solve_failed")]
    if "coord" not in o:
        return None, [], faults, None
    hass, dhw = o["coord"].hass, o["plant"]["dhw"]
    up = [kw for _d, i, kw in (getattr(hass, "issues", None) or ()) if i == setpoint_check.ISSUE_DHW]
    if not up:
        return False, [], faults, dhw
    n = len(hass.services.calls)
    flow = repairs.DhwSetpointRepairFlow()
    flow.hass, flow.data = hass, up[0].get("data")
    asyncio.run(flow.async_step_confirm({}))
    return True, [(s, x.get("value", x.get("temperature"))) for _d, s, x in hass.services.calls[n:]], faults, dhw


def grid(label, extra=None, at=45.0, drop=()):
    n = up = wr = 0
    for (m, mc), (s, sc), (r, row) in itertools.product(MODES.items(), SPACE.items(), ROWS.items()):
        cfg = {k: v for k, v in {**BASE, **mc, **sc, "pump_duty_mode": "observe", **(extra or {})}.items() if k not in drop}
        raised, writes, faults, _on = standing(cfg, row, at)
        assert not faults, faults
        n, up, wr = n + 1, up + bool(raised), wr + bool(writes)
        print(f"cell {label} | {m} | {s} | {r}: raised={raised} fix={writes}", flush=True)
    return n, up, wr


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--houses"), a.add_argument("--at", type=float, default=35.0)
    a = a.parse_args()
    c0, t0 = time.process_time(), time.thread_time()
    cmod._await_optimize = ss.stopped
    if a.houses:
        _axes, _t, spec = g.load_population()
        cfgs = [(g.gate_switches_by_forms(g.house_config(r, spec))[0], r) for r in json.load(open(a.houses))["houses"]]
        cfgs = [(c, r) for c, r in cfgs if c.get(KEY)]
        for label, patch in (("", REAL), ("perturbed_", guarded)):
            with mock.patch.object(setpoint_check, "_dhw", patch):
                got = [x for x in (standing(c, r, a.at) for c, r in cfgs) if not x[3]]
            print(f"RESULT {label}population_houses={len(got)} count\nRESULT {label}population_raised={sum(bool(x[0]) for x in got)} houses\n"
                  f"RESULT {label}population_fix_writes={sum(bool(x[1]) for x in got)} houses\nRESULT {label}population_faults={sum(bool(x[2]) for x in got)} houses", flush=True)
        return
    n, up, wr = grid("hot water off")
    print(f"RESULT houses={n} count\nRESULT raised={up} houses\nRESULT fix_writes={wr} houses")
    with mock.patch.object(setpoint_check, "_dhw", guarded):
        print(f"RESULT perturbed_raised={grid('perturbed')[1]} houses")
        print(f"RESULT perturbed_hot_water_on_raised={grid('perturbed, hot water on', {'dhw_enabled': True})[1]} houses")
    print(f"RESULT null_high_raised={grid('null, 65 degC', at=65.0)[1]} houses")
    print(f"RESULT null_unmapped_raised={grid('null, unmapped', drop=(KEY,))[1]} houses")
    print(f"RESULT control_on_raised={grid('hot water on', {'dhw_enabled': True})[1]} houses")
    print(f"RESULT control_duty_raised={grid('off, duty control', {'pump_duty_mode': 'control'})[1]} houses")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(1e-9, time.thread_time() - t0):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")


if __name__ == "__main__":
    main()
