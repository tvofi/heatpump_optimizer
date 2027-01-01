#!/usr/bin/env python3
"""D12-s1: what a water set-point is sent with the controller's limit sensors mapped.

Metric (one line): max_sent and min_sent = highest and lowest value written to the space set-point over eight hourly refreshes, degC.
Expected: none 53 and 25, high 30 and 25, low 53 and 25 (tolerance 0). Hooks: pump_arbiter:_setpoint_limits_c through _async_update_data.
Perturbation: mapping the maximum sensor (30 degC) takes max_sent from 53 to 30.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/flow_limits.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plant_cycle as pc
import dhw_off_writes as d

SENSOR = {"none": {}, "high": {"space_setpoint_high_limit_entity": "sensor.high"}, "low": {"space_setpoint_low_limit_entity": "sensor.low"}}


def main():
    for name, extra in SENSOR.items():
        cfg = {**d.BASE, **d.MODES["mode select"], **d.SPACE["flow set-point"], **extra}
        cfg.pop("dhw_setpoint_entity")
        o = pc.drive(cfg, {**d.ROWS["cold"], "follow": True, "acting": True, "operation_mode": "auto"}, cycles=8, step_min=60)
        sent = [v for _h, e, v in o["trace"] if e == "number.space"]
        print(f"RESULT {name}_max_sent={max(sent)} degC\nRESULT {name}_min_sent={min(sent)} degC")


if __name__ == "__main__":
    main()
