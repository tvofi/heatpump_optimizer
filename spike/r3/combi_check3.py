"""Round 3 spike: cooling check across all pump_mode.cooling_spellings() for both
CONF_NO_COOLING_CIRCUIT=False (hold + resume) and CONF_NO_COOLING_CIRCUIT=True
(supply_hold.return_heating), plus reminder note on driving #4942 quiet caps
through the coordinator (quiet_windows.py) rather than straight np.full(96, 3.0).
"""
import asyncio
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests/hastub"), str(ROOT / "custom_components")]

import numpy as np  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const as C, coordinator as cm, pump_mode  # noqa: E402
from profiles import prices, weather  # noqa: E402

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)


def _run_cooling_case(spelling: str, no_cooling_circuit: bool) -> dict:
    cfg = {
        "name": f"Cooling Test {spelling} ncc={no_cooling_circuit}",
        C.CONF_TIBBER_TOKEN: "tok",
        C.CONF_WEATHER_ENTITY: "weather.home",
        C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump",
        C.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode",
        C.CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        C.CONF_PUMP_DUTY_MODE: "control",
        C.CONF_NO_COOLING_CIRCUIT: no_cooling_circuit,
        C.CONF_HEAT_PUMP_MAX_POWER: 6.0,
        C.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.25,
        C.CONF_DHW_ENABLED: False,
    }
    dt_util.freeze(NOW)
    hass = FakeHass()
    ot, _, _, _ = (np.asarray(x, float) for x in weather("winter_cold", datetime(2026, 1, 15)))
    px = np.asarray(prices("winter_typical", datetime(2026, 1, 15)), float)
    hass.states.set("sensor.indoor", FakeState("19.5", unit="°C"))
    hass.states.set("sensor.outdoor", FakeState(f"{ot[24]:.1f}", unit="°C"))
    hass.states.set("switch.pump", FakeState("on"))
    # Offer both cooling and heating options so supply_hold.return_heating can resolve heating_for.
    hass.states.set(
        "select.mode",
        FakeState(spelling, attributes={"options": [spelling, "Heating", "Heating + DHW", "DHW"]}),
    )
    hass.states.set("number.space_sp", FakeState("35.0", unit="°C"))
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    h = NOW - timedelta(hours=6)
    coord._prices = [
        {"total": float(px[(i * 4) % len(px)]), "level": "NORMAL", "starts_at": (h + timedelta(hours=i)).isoformat()}
        for i in range(48)
    ]
    coord._weather_forecast = [
        {
            "datetime": (h + timedelta(hours=i)).isoformat(),
            "temperature": float(ot[(i * 4) % len(ot)]),
            "wind_speed": 3.0,
            "precipitation": 0.0,
            "humidity": 85.0,
        }
        for i in range(56)
    ]

    async def nf(*a, **k):
        return None

    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nf
    real_rip = cm._run_in_process
    cm._run_in_process = lambda fn, args, cancelled=None: fn(*args)
    try:
        async def go():
            await coord._async_update_data()
            for _ in range(5):
                await asyncio.sleep(0)
            cool_calls = [(a, b, dict(c or {})) for a, b, c in hass.services.calls]
            m0 = len(hass.services.calls)
            hass.states.set(
                "select.mode",
                FakeState("Heating", attributes={"options": [spelling, "Heating", "Heating + DHW", "DHW"]}),
            )
            dt_util.freeze(NOW + timedelta(minutes=30))
            await coord._async_update_data()
            for _ in range(5):
                await asyncio.sleep(0)
            heat_calls = [(a, b, dict(c or {})) for a, b, c in hass.services.calls[m0:]]
            return cool_calls, heat_calls

        cool_calls, heat_calls = asyncio.run(go())
    finally:
        cm._run_in_process = real_rip
        dt_util.freeze(None)
    return {
        "spelling": spelling,
        "no_cooling_circuit": no_cooling_circuit,
        "cool_calls": cool_calls,
        "heat_calls": heat_calls,
    }


def check_cooling_all():
    spellings = pump_mode.cooling_spellings()
    hold_results = [_run_cooling_case(sp, False) for sp in spellings]
    return_results = [_run_cooling_case(sp, True) for sp in spellings]
    hold_ok = all(r["cool_calls"] == [] and len(r["heat_calls"]) > 0 for r in hold_results)
    # With no_cooling_circuit=True, supply_hold.return_heating writes select.mode back to Heating
    # (never writes space_sp or switch.pump while still reading cooling).
    return_ok = all(
        any(a == "select" and b == "select_option" and c.get("entity_id") == "select.mode" for a, b, c in r["cool_calls"])
        and all(not (a == "number" and c.get("entity_id") == "number.space_sp") for a, b, c in r["cool_calls"])
        and len(r["heat_calls"]) > 0
        for r in return_results
    )
    out = {
        "cooling_spellings": spellings,
        "hold_count": len(hold_results),
        "hold_all_ok": hold_ok,
        "return_count": len(return_results),
        "return_all_ok": return_ok,
        "sample_hold": hold_results[0] if hold_results else None,
        "sample_return": return_results[0] if return_results else None,
    }
    if not hold_ok:
        out["hold_failures"] = [r for r in hold_results if not (r["cool_calls"] == [] and len(r["heat_calls"]) > 0)]
    if not return_ok:
        out["return_failures"] = [
            r for r in return_results
            if not (
                any(a == "select" and b == "select_option" and c.get("entity_id") == "select.mode" for a, b, c in r["cool_calls"])
                and all(not (a == "number" and c.get("entity_id") == "number.space_sp") for a, b, c in r["cool_calls"])
                and len(r["heat_calls"]) > 0
            )
        ]
    print("COOLING_ALL:", json.dumps(out))


if __name__ == "__main__":
    # Note (verdict Note 7): quiet-window cap checks in setup_outcomes.py MUST drive
    # quiet caps through the coordinator (quiet_windows.py), never by passing
    # np.full(96, 3.0) straight to solve_inputs.
    check_cooling_all()
