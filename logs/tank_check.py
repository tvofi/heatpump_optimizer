"""Fast focused killing script for R13-TANK-COLD-ALARM mutants."""
from __future__ import annotations

import asyncio
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests" / "hastub"))
sys.path.insert(0, str(ROOT / "tests"))

from harness import FakeHass
from homeassistant.util import dt as dtu
from heatpump_optimizer import issues, notifier, pump_schedule, tank_memory
from heatpump_optimizer.const import CONF_DHW_TEMP_ENTITY, MODE_AUTO, MODE_OFF
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.inputs import InputHealth, InputReading
from heatpump_optimizer.thermal_model import ThermalParameters

T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
ORIG_MONO = notifier.time.monotonic


def main() -> int:
    # 1. dhw disabled and dhw blocked return None
    off_params = ThermalParameters.from_config({"dhw_enabled": False})
    assert pump_schedule.measured_dhw_beside_floor(off_params, 30.0) is None, "dhw_enabled=False leaked"
    on_params = ThermalParameters.from_config({"dhw_enabled": True, "dhw_tank_setpoint": 55.0, "dhw_min_temp": 45.0})
    assert pump_schedule.measured_dhw_beside_floor(on_params, 30.0, dhw_blocked=True) is None, "dhw_blocked leaked"

    # 2. away sets heat_allowed=False and lowers floor
    away = types.SimpleNamespace(active=True, recovery_active=False, dhw_recovery_active=False, dhw_min_temperature=25.0)
    res = pump_schedule.measured_dhw_beside_floor(on_params, 20.0, away_state=away)
    assert res == (20.0, 25.0, False), f"unexpected away result: {res}"

    # 3. mode off returns None via tank_memory.dhw_beside_floor
    cfg = EntryConfig.from_mapping({"dhw_enabled": True, CONF_DHW_TEMP_ENTITY: "sensor.tank"})
    health = InputHealth({CONF_DHW_TEMP_ENTITY: InputReading(CONF_DHW_TEMP_ENTITY, "sensor.tank", value=35.0)})
    assert tank_memory.dhw_beside_floor(on_params, cfg, health, MODE_OFF) is None, "MODE_OFF leaked"
    assert tank_memory.dhw_beside_floor(on_params, cfg, health, MODE_AUTO) == (35.0, 42.0, True)

    # 4. no-tank store omits cold_dhw key
    hass = FakeHass()
    n = notifier.Notifier(hass, "e1", lambda coro: coro.close(), "Home")
    assert "cold_dhw" not in n._saved_document(), "cold_dhw leaked into empty store"

    # 5. cold tank alarm shows limit/clear placeholders
    clock = [0.0]
    notifier.time.monotonic = lambda: clock[0]
    try:
        for i in range(11):
            dtu.freeze(T0 + timedelta(minutes=30 * i))
            n.watch_cold(cfg, None, (38.0, 42.0, True))
        cold_id = issues.notice_id(notifier.ISSUE_DHW_COLD, "e1")
        hits = [kw for _d, iid, kw in hass.issues if iid == cold_id]
        assert hits, f"dhw_cold not raised: {[(i, k) for _, i, k in hass.issues]}"
        ph = hits[-1]["translation_placeholders"]
        assert ph.get("limit") == "40" and ph.get("clear") == "41.5", f"bad placeholders: {ph}"

        # 6. unread tank sensor raises dhw_cold_unread after 1h
        dtu.freeze(T0 + timedelta(hours=6))
        clock[0] = 0.0
        n.watch_cold(cfg, None, (None, 42.0, True))
        clock[0] = notifier.UNREAD_S + 1.0
        n.watch_cold(cfg, None, (None, 42.0, True))
        unread_id = issues.notice_id(notifier.ISSUE_DHW_COLD_UNREAD, "e1")
        assert any(iid == unread_id for _d, iid, _kw in hass.issues), (
            f"dhw_cold_unread missing: {[i for _, i, _ in hass.issues]}"
        )
    finally:
        dtu.freeze(None)
        notifier.time.monotonic = ORIG_MONO
    print("tank_check: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
