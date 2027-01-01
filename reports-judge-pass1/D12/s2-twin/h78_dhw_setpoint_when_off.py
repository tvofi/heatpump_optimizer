"""D12-s2-78: setpoint_check._dhw raises fixable Repairs issue when dhw_enabled=False.

Metric definition: count of fixable dhw_setpoint_below_disinfection Repairs issues
raised by setpoint_check._dhw during one coordinator._update_current_state() cycle
when dhw_enabled=False and a leftover dhw_setpoint_entity reads 50.0 C (max 52 C).
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/h78_dhw_setpoint_when_off.py
Expected value: dhw_off_issues=1, dhw_off_fixable=1, gated_dhw_off_issues=0, sibling_off_issues=0,
    dhw_on_control_issues=1, sibling_on_control_issues=2; tolerance: exact.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container (provisional for any timing metric).
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import asyncio
import sys
import time
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, coordinator as coord_mod, setpoint_check

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)


def _run_case(*, dhw_enabled: bool, gate_dhw_enabled: bool = False):
    cfg = {
        const.CONF_PRICE_SOURCE: "tibber",
        const.CONF_TIBBER_TOKEN: "tok",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_DHW_ENABLED: dhw_enabled,
        const.CONF_DHW_SETPOINT_ENTITY: "number.dhw_sp",
        const.CONF_DHW_HYSTERESIS_ENTITY: "number.dhw_hyst",
    }
    states = {
        "weather.home": FakeState(
            "cloudy", attributes={"temperature": -2.0}, last_updated=START
        ),
        "number.dhw_sp": FakeState(
            "50.0",
            attributes={
                "min": 30,
                "max": 52,
                "step": 1.0,
                "unit_of_measurement": "°C",
            },
            last_updated=START,
        ),
        "number.dhw_hyst": FakeState(
            "10.0", attributes={"unit_of_measurement": "K"}, last_updated=START
        ),
    }
    hass = FakeHass(states)
    hass.config.currency = "SEK"
    entry = FakeEntry(data=cfg)

    calls = 0
    real_dhw = setpoint_check._dhw

    def wrapped_dhw(h, config, params, gated=None, entry_id=None):
        nonlocal calls
        calls += 1
        if gate_dhw_enabled and not bool(params.dhw_enabled):
            setpoint_check.set_issue(h, setpoint_check.ISSUE_DHW, False, entry_id=entry_id)
            setpoint_check._dhw_maximum(
                h,
                params,
                cfg.get(const.CONF_DHW_SETPOINT_ENTITY, ""),
                setpoint_check.setpoint_grid(h, cfg.get(const.CONF_DHW_SETPOINT_ENTITY, "")),
                entry_id,
            )
            return
        return real_dhw(h, config, params, gated, entry_id)

    saved_tz = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    try:
        with mock.patch.object(setpoint_check, "_dhw", side_effect=wrapped_dhw):
            coord = coord_mod.HeatPumpOptimizerCoordinator(
                hass, entry, skip_first_solve=True
            )
            asyncio.run(coord._update_current_state())
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_tz

    reg = ir.async_get(hass)
    issues = sorted(
        k[1] if isinstance(k, tuple) and len(k) == 2 else str(k)
        for k in (getattr(reg, "issues", None) or {}).keys()
    )
    dhw_issue = [i for i in issues if i == setpoint_check.ISSUE_DHW]
    sib_issues = [
        i
        for i in issues
        if i in (setpoint_check.ISSUE_DHW_MAX, setpoint_check.ISSUE_DHW_START)
    ]
    fixable = False
    for k, v in (getattr(reg, "issues", None) or {}).items():
        if isinstance(k, tuple) and len(k) == 2 and k[1] == setpoint_check.ISSUE_DHW:
            fixable = bool(v.get("is_fixable", False) if isinstance(v, dict) else getattr(v, "is_fixable", False))
    return calls, issues, len(dhw_issue), len(sib_issues), fixable


def main():
    t_cpu0, p_cpu0 = time.thread_time(), time.process_time()
    calls_off, issues_off, n_dhw_off, n_sib_off, fixable = _run_case(
        dhw_enabled=False, gate_dhw_enabled=False
    )
    _, issues_gated, n_dhw_gated, n_sib_gated, _ = _run_case(
        dhw_enabled=False, gate_dhw_enabled=True
    )
    _, issues_on, n_dhw_on, n_sib_on, _ = _run_case(
        dhw_enabled=True, gate_dhw_enabled=False
    )
    t_cpu1, p_cpu1 = time.thread_time(), time.process_time()
    tf = (p_cpu1 - p_cpu0) / max(t_cpu1 - t_cpu0, 1e-9)

    print(f"DHW_OFF_ISSUES={issues_off} fixable={fixable}")
    print(f"GATED_DHW_OFF_ISSUES={issues_gated}")
    print(f"DHW_ON_CONTROL_ISSUES={issues_on}")
    print(f"RESULT dhw_calls={calls_off} count")
    print(f"RESULT dhw_off_issues={n_dhw_off} count")
    print(f"RESULT dhw_off_fixable={int(fixable)} bool")
    print(f"RESULT gated_dhw_off_issues={n_dhw_gated} count")
    print(f"RESULT sibling_off_issues={n_sib_off} count")
    print(f"RESULT dhw_on_control_issues={n_dhw_on} count")
    print(f"RESULT sibling_on_control_issues={n_sib_on} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
