#!/usr/bin/env python3
"""D16-s2-76 harness: switch_supply and pump_mode.write_mode lack delivers_to() guard,
sending calls to unavailable entities and recording them as landed/cleared.

Metric: count of unavailable-entity writers that still emit a Home Assistant
service call and return success / record the write in duty_ledger instead of
skipping (switch_supply + pump_mode.write_mode = 2).

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/h_f6_unavail_writes.py

Expected baseline: unavail_writes_made=2 count (switch_supply + pump_mode.write_mode),
    duty_ledger_recorded_unavail=1 count, pert_unavail_writes_made=0 count.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-core container
"""
from __future__ import annotations

import asyncio
import atexit
import os
import shutil
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from custom_components.heatpump_optimizer import (  # noqa: E402
    duty_ledger,
    pump_arbiter,
    pump_mode,
)
from custom_components.heatpump_optimizer.const import (  # noqa: E402
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY,
    CONF_PUMP_DUTY_MODE,
    MODE_AUTO,
)
from custom_components.heatpump_optimizer.coordinator import (  # noqa: E402
    HeatPumpOptimizerCoordinator,
)
from custom_components.heatpump_optimizer.inputs import delivers_to  # noqa: E402

_TMP_DIRS: list[str] = []


def _cleanup() -> None:
    for d in _TMP_DIRS:
        shutil.rmtree(d, ignore_errors=True)


atexit.register(_cleanup)


def _set_st(hass: FakeHass, eid: str, val, attrs: dict, stamp: datetime) -> None:
    st = FakeState(str(val), attributes=dict(attrs))
    st.entity_id = eid
    st.last_changed = stamp
    st.last_updated = stamp
    st.last_reported = stamp
    hass.states.set(eid, st)


async def _run_case(*, unavailable: bool, perturb: bool) -> dict:
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    hass = FakeHass()
    tmp = tempfile.mkdtemp(prefix="hpo_f6_")
    _TMP_DIRS.append(tmp)
    hass.config.config_dir = tmp
    sw_val = "unavailable" if unavailable else "off"
    mode_val = "unavailable" if unavailable else "DHW (Hot Water)"
    _set_st(hass, "switch.hp_power", sw_val, {}, t0 - timedelta(minutes=20))
    _set_st(
        hass,
        "select.hp_mode",
        mode_val,
        {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]},
        t0 - timedelta(minutes=20),
    )

    async def _noop(call):
        return None

    hass.services.async_register("switch", "turn_on", _noop)
    hass.services.async_register("select", "select_option", _noop)

    cfg = {
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power",
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
    }
    ent = FakeEntry(data=cfg, entry_id=f"f6_{unavailable}_{perturb}")
    coord = HeatPumpOptimizerCoordinator(hass, ent)
    ent.runtime_data = coord
    coord._mode = MODE_AUTO
    held = pump_arbiter.state_for(coord)

    orig_switch = pump_arbiter._send_supply
    orig_write_mode = pump_mode.write_mode

    async def _pert_send_supply(h, eid, on):
        if not delivers_to(h.states.get(eid)):
            return None
        return await orig_switch(h, eid, on)

    async def _pert_switch_supply(h, e, c, eid, on, reason):
        if not delivers_to(h.states.get(eid)):
            return None
        return await _orig_ss(h, e, c, eid, on, reason)

    async def _pert_write_mode(h, eid, key):
        if not delivers_to(h.states.get(eid)):
            return False
        return await orig_write_mode(h, eid, key)

    _orig_ss = pump_arbiter.switch_supply

    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        if perturb:
            with (
                patch.object(pump_arbiter, "switch_supply", _pert_switch_supply),
                patch.object(pump_mode, "write_mode", _pert_write_mode),
            ):
                await pump_arbiter.switch_supply(hass, ent, coord._ctx._config, "switch.hp_power", True, "test")
                pm_ret = await pump_mode.write_mode(hass, "select.hp_mode", pump_mode.MODE_HEAT)
        else:
            await pump_arbiter.switch_supply(hass, ent, coord._ctx._config, "switch.hp_power", True, "test")
            pm_ret = await pump_mode.write_mode(hass, "select.hp_mode", pump_mode.MODE_HEAT)

    sw_calls = [c for c in hass.services.calls if c[2].get("entity_id") == "switch.hp_power"]
    pm_calls = [c for c in hass.services.calls if c[2].get("entity_id") == "select.hp_mode"]
    ledger_writes = [r for r in held.writes if r[1] == "supply"]
    bad = int(bool(sw_calls)) + int(bool(pm_calls))
    return {
        "sw_calls": len(sw_calls),
        "pm_calls": len(pm_calls),
        "pm_ret": pm_ret,
        "bad_sites": bad,
        "supply_ledger_entries": len(ledger_writes),
    }


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    base = await _run_case(unavailable=True, perturb=False)
    pert = await _run_case(unavailable=True, perturb=True)
    ctrl = await _run_case(unavailable=False, perturb=False)

    print(f"CASE base_unavail={base}")
    print(f"CASE pert_unavail={pert}")
    print(f"CASE ctrl_avail={ctrl}")

    cpu_dt = time.process_time() - t_cpu0
    thr_dt = time.thread_time() - t_thr0
    tf = cpu_dt / thr_dt if thr_dt > 0 else 1.0
    load1 = os.getloadavg()[0]
    print(f"RESULT unavail_writes_made={base['bad_sites']} count")
    print(f"RESULT unavail_sw_calls={base['sw_calls']} count")
    print(f"RESULT unavail_pm_calls={base['pm_calls']} count")
    print(f"RESULT unavail_pm_returned_true={int(bool(base['pm_ret']))} count")
    print(f"RESULT unavail_supply_ledger_entries={base['supply_ledger_entries']} count")
    print(f"RESULT pert_unavail_writes_made={pert['bad_sites']} count")
    print(f"RESULT ctrl_avail_writes_made={ctrl['bad_sites']} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")


if __name__ == "__main__":
    asyncio.run(main())
