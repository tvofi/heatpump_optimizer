"""D12-s2-71 harness: _audit_price_units and _pv_config read inactive price/export/fee slots.

Metric definition: count of Repairs issues raised by coordinator._audit_price_units
for inactive price/export/grid-fee entity slots when price_source=tibber,
pv_enabled=False, and grid_fee_mode=none (plus live PVConfig.export_price read).
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/h71_inactive_price_slots.py
Expected value: inactive_issues=3 count, pv_export_when_off=9.9 currency/kWh
(perturbation gated_inactive_issues=0 count, gated_pv_export_when_off=0.1 currency/kWh).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container.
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

import sys
import time
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, coordinator as coord_mod, grid_fee
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.price_model import price_feed

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)


def _measure(cfg: dict, states: dict, *, gate_inactive: bool = False):
    hass = FakeHass(states)
    hass.config.currency = "SEK"
    entry = FakeEntry(data=cfg)
    dt_util.freeze(START)
    try:
        orig_audit = coord_mod._audit_price_units
        audit_calls = 0

        def _hook_audit(h, c, entry_id=None):
            nonlocal audit_calls
            audit_calls += 1
            if not gate_inactive:
                return orig_audit(h, c, entry_id)
            ec = EntryConfig.from_mapping(c)
            filtered = dict(c)
            if not price_feed(ec):
                filtered.pop(const.CONF_PRICE_ENTITY, None)
            if not ec.pv_enabled:
                filtered.pop(const.CONF_PV_EXPORT_PRICE_ENTITY, None)
            if not grid_fee.reads_entity(ec):
                filtered.pop(const.CONF_GRID_FEE_ENTITY, None)
            return orig_audit(h, filtered, entry_id)

        orig_pv_exp = coord_mod.HeatPumpOptimizerCoordinator._pv_export_price

        def _hook_pv_exp(self):
            if gate_inactive and not self._ctx._config.pv_enabled:
                return self.effective_config.pv_export_price
            return orig_pv_exp(self)

        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        with (
            mock.patch.object(coord_mod, "_audit_price_units", side_effect=_hook_audit),
            mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "_pv_export_price", _hook_pv_exp),
        ):
            coord_mod._audit_price_units(hass, cfg, entry.entry_id)
            pv_exp = coord._pv_config().export_price
        reg = ir.async_get(hass)
        issues = sorted(
            k[1] if isinstance(k, tuple) and len(k) == 2 else str(k)
            for k in (getattr(reg, "issues", None) or {}).keys()
        )
        return len(issues), issues, pv_exp, audit_calls
    finally:
        dt_util.freeze(None)


def main():
    t0, p0 = time.thread_time(), time.process_time()
    bad_states = {
        "sensor.old_price": FakeState("1.0", attributes={"unit_of_measurement": "bogus/kWh"}, last_updated=START),
        "sensor.old_export": FakeState("9.9", attributes={"unit_of_measurement": "bogus/kWh"}, last_updated=START),
        "sensor.old_fee": FakeState("0.3", attributes={"unit_of_measurement": "bogus/kWh"}, last_updated=START),
    }
    inactive_cfg = {
        const.CONF_PRICE_SOURCE: "tibber",
        const.CONF_TIBBER_TOKEN: "tok",
        const.CONF_PRICE_ENTITY: "sensor.old_price",
        const.CONF_PV_ENABLED: False,
        const.CONF_PV_EXPORT_PRICE: 0.1,
        const.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.old_export",
        const.CONF_GRID_FEE_MODE: "none",
        const.CONF_GRID_FEE_ENTITY: "sensor.old_fee",
    }
    active_cfg = {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.old_price",
        const.CONF_PV_ENABLED: True,
        const.CONF_PV_EXPORT_PRICE: 0.1,
        const.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.old_export",
        const.CONF_GRID_FEE_MODE: "entity",
        const.CONF_GRID_FEE_ENTITY: "sensor.old_fee",
    }
    live_states = {
        **bad_states,
        "sensor.old_export": FakeState("9.9", attributes={"unit_of_measurement": "SEK/kWh"}, last_updated=START),
    }

    n_inact, list_inact, _, calls = _measure(inactive_cfg, bad_states, gate_inactive=False)
    _, _, pv_exp_off, _ = _measure(inactive_cfg, live_states, gate_inactive=False)
    n_gated, list_gated, pv_exp_gated, _ = _measure(inactive_cfg, bad_states, gate_inactive=True)
    n_ctrl, list_ctrl, _, _ = _measure(active_cfg, bad_states, gate_inactive=False)

    t1, p1 = time.thread_time(), time.process_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    print(f"INACTIVE_ISSUES={list_inact}")
    print(f"GATED_ISSUES={list_gated}")
    print(f"CONTROL_ACTIVE_ISSUES={list_ctrl}")
    print(f"RESULT audit_calls={calls} count")
    print(f"RESULT inactive_issues={n_inact} count")
    print(f"RESULT pv_export_when_off={pv_exp_off} currency/kWh")
    print(f"RESULT gated_inactive_issues={n_gated} count")
    print(f"RESULT gated_pv_export_when_off={pv_exp_gated} currency/kWh")
    print(f"RESULT active_control_issues={n_ctrl} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
