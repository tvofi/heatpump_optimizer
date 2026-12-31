#!/usr/bin/env python3
"""D12-s1: a house whose hot water is switched OFF in the options still has its hot-water set-point written.

Metric (one line): written = houses with dhw_enabled off, duty control and a mapped dhw_setpoint_entity whose set-point entity the
integration writes in one refresh; parked_hours = hours of one followed day that entity then stands at 30 degC or lower.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/dhw_off_writes.py [--part grid|day-cold|day-mild|mode|null|all]
Expected: written=8 of 8, parked_hours_cold=9, parked_hours_mild=5, perturbed_written=0, perturbed_parked_hours=0 (tolerance 0). Counts only: immune to box load.
Hooks: heatpump_optimizer.pump_arbiter:desired, through HeatPumpOptimizerCoordinator._async_update_data.
Perturbation (in memory): desired() returns no hot-water value where params.dhw_enabled is false -> written 0, parked hours 0.
Null control: duty control on observe, or no mapped set-point entity: 0 writes.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud container, 4 vCPU, Linux 6.18.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plant_cycle as pc
import argparse, itertools, resource, time  # noqa: E401
from unittest import mock
from heatpump_optimizer import pump_arbiter

SP = "number.dhw_setpoint"
BASE = {"tibber_token": "x", "price_source": "tibber", "weather_entity": "weather.home", "target_temperature": 21.0, "min_temperature": 19.0, "max_temperature": 23.0,
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "pump_duty_mode": "control",
        "dhw_enabled": False, "dhw_setpoint_entity": SP, "dhw_temp_entity": "sensor.tank", "dhw_setpoint": 55.0, "dhw_tank_volume": 200.0}
MODES = {"mode select": {"heat_pump_mode_entity": "select.mode"}, "no mode select": {}}
SPACE = {"indoor set-point": {"space_setpoint_entity": "number.space", "space_setpoint_unit": "indoor"},
         "flow set-point": {"space_setpoint_entity": "number.space", "space_setpoint_unit": "flow"}}
ROWS = {"cold": {"climate": "winter_cold", "price_shape": "winter_typical"}, "mild": {"climate": "winter_mild", "price_shape": "flat"}}
REAL = pump_arbiter.desired


def fixed(coord, inp, *a, **k):
    cmd = REAL(coord, inp, *a, **k)
    if getattr(inp.params, "dhw_enabled", True) or cmd is None:
        return cmd
    return cmd._replace(dhw_setpoint=None) if hasattr(cmd, "_replace") else pump_arbiter.replace(cmd, dhw_setpoint=None)


def sent(cfg, row, cycles=1, step=60):
    o = pc.drive(cfg, {**row, "follow": True, "operation_mode": "auto"}, cycles=cycles, step_min=step)
    assert not o["faults"], o
    return [(h, v) for h, e, v in o["trace"] if e == SP], o


def grid(patch):
    n = w = 0
    for (m, mc), (s, sc), (r, row) in itertools.product(MODES.items(), SPACE.items(), ROWS.items()):
        t, o = sent({**BASE, **mc, **sc}, row)
        n, w = n + 1, w + bool(t)
        print(f"cell {patch} | {m} | {s} | {r}: writes={t} space_plan_kw_steps={o['space']} dhw_plan={o['dhw']}", flush=True)
    return n, w


def day(cfg, label, climate="mild"):
    t, o = sent(cfg, ROWS[climate], cycles=24)
    value, low, hist = 50.0, 0, dict(t)
    for h in range(24):
        value = hist.get(float(h), value)
        low += value <= 30.0
    print(f"day {label}: writes={t}", flush=True)
    return low, max((v for _h, v in t), default=0.0)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--part", default="all")
    a = a.parse_args()
    c0, t0 = time.process_time(), time.thread_time()
    if a.part in ("grid", "all"):
        n, w = grid("as shipped")
        print(f"RESULT written={w} houses\nRESULT houses={n} count")
        with mock.patch.object(pump_arbiter, "desired", fixed):
            print(f"RESULT perturbed_written={grid('perturbed')[1]} houses")
    cfg = {**BASE, **MODES["mode select"], **SPACE["indoor set-point"]}
    for c in ROWS:
        if a.part in (f"day-{c}", "all"):
            low, top = day(cfg, f"hot water off, {c}", c)
            print(f"RESULT parked_hours_{c}={low} h\nRESULT day_max_{c}={top} degC")
    if a.part in ("mode", "all"):
        words = ["cool", "heat", "DHW", "COOLDHW", "HEATDHW"]
        acting = {"acting": True, "states": {"CONF_HEAT_PUMP_MODE_ENTITY": ["HEATDHW", {"options": words}]}}
        for label, on in (("off", False), ("on", True)):
            _t, o = sent({**cfg, "dhw_enabled": on}, {**ROWS["cold"], **acting}, cycles=12)
            seen = [x["option"] for _d, sv, x in o["writes"] if sv == "select_option"]
            print(f"RESULT mode_words_hot_water_{label}={len(seen)} count {seen} dhw_setpoint={_t}", flush=True)
    if a.part in ("null", "all"):
        print(f"RESULT null_observe_writes={len(sent({**cfg, 'pump_duty_mode': 'observe'}, ROWS['cold'], cycles=6)[0])} count")
        print(f"RESULT null_unmapped_writes={len(sent({k: v for k, v in cfg.items() if k != 'dhw_setpoint_entity'}, ROWS['cold'], cycles=6)[0])} count")
        with mock.patch.object(pump_arbiter, "desired", fixed):
            print(f"RESULT perturbed_parked_hours={day(cfg, 'perturbed')[0]} h")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(1e-9, time.thread_time() - t0):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")


if __name__ == "__main__":
    main()
