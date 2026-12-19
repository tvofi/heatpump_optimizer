#!/usr/bin/env python3
"""D12 slice 3 (M3 heat-pump axes, M5 null control): one-level sweep.

Metric: per heat-pump-axis cell, FAIL when setup + two real coordinator
cycles raise, publish no `space_plan`, write a service call to an entity the
config never named, or log an ERROR/exception from `custom_components.heatpump_optimizer`;
counted on two arms: `min` (coord_minimal + indoor/outdoor) and `ref`
(coord_all_features + indoor/outdoor, the null control).
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/k3_sweep.py [--tsv OUT] [--perturb drop_indoor|noplan]
Expected at baseline: fail_min=0 fail_ref=0 (58 cells). Sensitivity arm
`--perturb noplan` (the seam's `space_plan` dropped in memory): fail counts rise
to the auto-mode cells (measured 55 of 58 per arm; off/comfort/boost name a reason).
`--perturb drop_indoor` (indoor sensor omitted) leaves 0/0: the plan still publishes.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux container.
Instrumented symbol: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data.
Count key: the dict that seam returns (`space_plan`), the calls recorded by
tests/harness.py:FakeServices.async_call, and log records at ERROR from the package.
Enumerator: python3 tools/audit/enumerate.py d12-cells | cut -f1 | grep -E "$RE" (RE in k3_cells.sh).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k3_cycle as K  # noqa: E402  (thread pin happens there before numpy)

import argparse  # noqa: E402
import logging  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import golden  # noqa: E402
from heatpump_optimizer import const as C  # noqa: E402

STATES = {
    "CONF_COMPRESSOR_FREQ_ENTITY": ("sensor.hp_freq", ("45", {"unit_of_measurement": "Hz"})),
    "CONF_COP_ENTITY": ("sensor.hp_cop", "3.2"),
    "CONF_ENERGY_ENTITY": ("sensor.hp_energy", ("1234.5", {"unit_of_measurement": "kWh", "state_class": "total_increasing"})),
    "CONF_HEAT_ENERGY_ENTITY": ("sensor.hp_heat_energy", ("4000.0", {"unit_of_measurement": "kWh", "state_class": "total_increasing"})),
    "CONF_POWER_ENTITY": ("sensor.hp_power", ("1.8", {"unit_of_measurement": "kW"})),
    "CONF_THERMAL_POWER_ENTITY": ("sensor.hp_thermal", ("5.2", {"unit_of_measurement": "kW"})),
    "CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY": ("binary_sensor.hp_backup", "off"),
    "CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY": ("binary_sensor.hp_caplim", "off"),
    "CONF_HEAT_PUMP_DEFROST_ENTITY": ("binary_sensor.hp_defrost", "off"),
    "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY": ("binary_sensor.hp_booster", "off"),
    "CONF_HEAT_PUMP_FAULT_ENTITY": ("binary_sensor.hp_fault", "off"),
    "CONF_HEAT_PUMP_ONLINE_ENTITY": ("binary_sensor.hp_online", "on"),
    "CONF_HEAT_PUMP_DUTY_ENTITY": ("sensor.hp_duty", "heating"),
    "CONF_HEAT_PUMP_MODE_ENTITY": ("select.hp_mode", "heating"),
    "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY": ("sensor.hp_return", ("30.0", {"unit_of_measurement": "°C"})),
    "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY": ("sensor.hp_supply", ("35.0", {"unit_of_measurement": "°C"})),
    "CONF_HEAT_PUMP_SWITCH_ENTITY": ("switch.hp", "on"),
    "CONF_SPACE_SETPOINT_ENTITY": ("number.hp_setpoint", ("21.0", {"min": 5, "max": 30, "step": 0.5})),
    "CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY": ("number.hp_sp_high", "25.0"),
    "CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY": ("number.hp_sp_low", "15.0"),
    "CONF_HEAT_CURVE_DISPLACE_ENTITY": ("number.hp_displace", ("0.0", {"min": -10, "max": 10, "step": 0.5})),
}
AXIS_KEY = {"compressor_modulation": C.CONF_COMPRESSOR_MODULATION,
            "heat_curve_target_kind": C.CONF_HEAT_CURVE_TARGET_KIND,
            "space_setpoint_unit": C.CONF_SPACE_SETPOINT_UNIT,
            "pump_duty_mode": C.CONF_PUMP_DUTY_MODE}
RE = (r"compressor_modulation=|CONF_COMPRESSOR_FREQ_ENTITY|CONF_HEAT_PUMP_|CONF_POWER_ENTITY|"
      r"CONF_ENERGY_ENTITY|CONF_HEAT_ENERGY_ENTITY|CONF_THERMAL_POWER_ENTITY|CONF_COP_ENTITY|"
      r"CONF_SPACE_SETPOINT|CONF_HEAT_CURVE_DISPLACE_ENTITY|heat_curve_target_kind=|"
      r"space_setpoint_unit=|pump_duty_mode=|operation_mode=")


class _Errs(logging.Handler):
    def __init__(self):
        super().__init__(logging.ERROR)
        self.recs = []

    def emit(self, record):
        if "heatpump_optimizer" in record.name:
            self.recs.append(f"{record.name}: {record.getMessage()[:160]}")


def cells():
    out = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d12-cells"],
                         capture_output=True, text=True, check=True).stdout
    return sorted(l.split("\t")[0] for l in out.splitlines() if re.search(RE, l))


def cell_config(cell):
    m = re.match(r"level (\w+)=(.+)$", cell)
    axis, level = m.group(1), m.group(2)
    cfg, states, mode = {}, {}, None
    if axis.startswith("CONF_"):
        if level == "present":
            eid, st = STATES[axis]
            cfg[getattr(C, axis)] = eid
            states[eid] = st
    elif axis == "operation_mode":
        mode = level
    else:
        cfg[AXIS_KEY[axis]] = level
    return cfg, states, mode


def run(cell, arm, perturb):
    base = dict(golden.coordinator_scenarios()["coord_minimal" if arm == "min" else "coord_all_features"])
    cfg, states, mode = cell_config(cell)
    base.update(cfg)
    allst = dict(K.BASE_STATES)
    allst.update(states)
    if perturb == "drop_indoor":
        allst.pop("sensor.indoor", None)
    h = _Errs()
    logging.getLogger().addHandler(h)

    def before(hass, coord):
        if mode:
            import asyncio
            asyncio.get_event_loop
            coord._mode = mode
    try:
        r = K.run_cycle(base, allst, cycles=2, before=before)
    finally:
        logging.getLogger().removeHandler(h)
    named = {v for v in r["coord"].entry.data.values() if isinstance(v, str)} if r["coord"] else set()
    stray = sorted({e for _, _, e in r["calls"] if e and e not in named and not any(e in n for n in named)})
    reasons = []
    if not r["ok"]:
        reasons.append("raise:" + r["err"])
    elif not K.plan_published(r["data"]) and not (
            mode in ("off", "comfort", "boost")
            and (getattr(r["coord"], "_current_action", None) or {}).get("space_reason")):
        # a fixed mode publishes no space_plan by design; it must name its reason
        reasons.append("no_plan")
    if stray:
        reasons.append("stray_write:" + ",".join(map(str, stray)))
    if h.recs:
        reasons.append("error_log:" + " | ".join(h.recs[:3]))
    return reasons, r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv")
    ap.add_argument("--perturb", default="")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    if a.perturb == "noplan":
        # sensitivity arm: the production seam stops publishing the space plan
        from heatpump_optimizer import coordinator as cm
        orig = cm.HeatPumpOptimizerCoordinator._build_data_dict

        def build(self, *x, **k):
            d = orig(self, *x, **k)
            d.pop("space_plan", None)
            return d
        cm.HeatPumpOptimizerCoordinator._build_data_dict = build
    t0, c0 = time.time(), time.process_time()
    cs = cells()
    if a.only:
        cs = [c for c in cs if re.search(a.only, c)]
    fails = {"min": 0, "ref": 0}
    rows = []
    for c in cs:
        for arm in ("min", "ref"):
            reasons, _ = run(c, arm, a.perturb)
            if reasons:
                fails[arm] += 1
            print(f"{c}\t{arm}\t{'FAIL ' + '; '.join(reasons) if reasons else 'ok'}", flush=True)
            rows.append((c, arm, reasons))
    if a.tsv:
        with open(a.tsv, "w") as f:
            for c, arm, reasons in rows:
                f.write(f"{c}\t{arm}\t{'FAIL' if reasons else 'ok'}\t{'; '.join(reasons)}\n")
    print(f"RESULT universe={len(cs)} cells")
    print(f"RESULT examined={len(cs)} cells")
    print(f"RESULT fail_min={fails['min']} cells")
    print(f"RESULT fail_ref={fails['ref']} cells")
    K.footer(t0, c0)


if __name__ == "__main__":
    main()
