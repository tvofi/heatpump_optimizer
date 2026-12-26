"""Round 2 spike: verify combi (#4938, #4939/#4941, #4942), cooling hold (Point 6),
and house 23 switch-unlike-plan (Note 8) on main d8f38327b8."""
import asyncio
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests/hastub"), str(ROOT / "custom_components")]
sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402
import generality_matrix as M  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const as C, coordinator as cm, pump_mode  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402
from profiles import prices, weather  # noqa: E402

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)


def check_cooling():
    """Point 6: cooling mode holds space writes, then switching back restores control."""
    cfg = {
        "name": "Cooling Test",
        C.CONF_TIBBER_TOKEN: "tok",
        C.CONF_WEATHER_ENTITY: "weather.home",
        C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump",
        C.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode",
        C.CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        C.CONF_PUMP_DUTY_MODE: "control",
        C.CONF_NO_COOLING_CIRCUIT: False,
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
    hass.states.set("select.mode", FakeState("Cool"))
    hass.states.set("number.space_sp", FakeState("35.0", unit="°C"))
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    h = NOW - timedelta(hours=6)
    coord._prices = [{"total": float(px[(i * 4) % len(px)]), "level": "NORMAL", "starts_at": (h + timedelta(hours=i)).isoformat()} for i in range(48)]
    coord._weather_forecast = [{"datetime": (h + timedelta(hours=i)).isoformat(), "temperature": float(ot[(i * 4) % len(ot)]), "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for i in range(56)]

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
            # Return pump mode to heating; control must resume.
            hass.states.set("select.mode", FakeState("Heating"))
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
    print("COOLING:", json.dumps({"cool_calls": cool_calls, "heat_calls": heat_calls, "cooling_spellings": pump_mode.cooling_spellings()}))


def check_combi_cap_4942():
    """Issue #4942: combi sum check with power_caps_extra at 3 kW on a 5 kW pump."""
    real_c, real_v = M.row_to_config, M.validate_optimizer_result
    M.row_to_config = lambda r, s: {
        **real_c(r, s),
        C.CONF_DHW_COMBI_TANK_ENABLED: True,
        C.CONF_HEAT_PUMP_MAX_POWER: 5.0,
        C.CONF_QUIET_SILENT_WINDOWS: "00:00-24:00",
        C.CONF_SILENT_MODE_FRACTION: 0.6,
        C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.cap",
    }
    # Check optimizer directly with power_caps_extra=3.0 on the first 5 combi rows.
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalState
    from profiles import solve_inputs
    ax, _, spec = M.load_population()
    rows = M.generate_covering_array(ax)
    M.row_to_config = real_c
    seen = []
    for i, r in enumerate(rows):
        cfg = {**real_c(r, spec), C.CONF_DHW_COMBI_TANK_ENABLED: True, C.CONF_HEAT_PUMP_MAX_POWER: 5.0}
        p = ThermalParameters.from_config(cfg)
        if not p.combi_tank_active:
            continue
        ot_raw, wi_raw, ra_raw, so_raw = weather(r["climate"], M.SMOKE_START)
        pr = np.asarray(prices(r["price_shape"], M.SMOKE_START), float)
        caps = np.full(96, 3.0)
        oc = OptimizationConfig(horizon_hours=24.0, time_step_minutes=15)
        opt = HeatPumpOptimizer(ThermalModel(p), oc)
        st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot_raw[0]), dhw_temperature=50.0, dhw_hours_since_legionella=20.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=40.0, wood_tank_temperature=45.0 if p.wood_tank_configured else None)
        res = opt.optimize(inputs=solve_inputs(initial_state=st, prices=pr, outdoor_temps=np.asarray(ot_raw, float), wind_speeds=np.asarray(wi_raw, float), precipitation=np.asarray(ra_raw, float), solar_radiation=np.asarray(so_raw, float), start_time=M.SMOKE_START, power_caps_extra=caps))
        d = np.asarray(res.dhw_power_schedule if res.dhw_power_schedule is not None and len(res.dhw_power_schedule) else np.zeros(96), float)
        tot = np.asarray(res.power_schedule, float) + d
        seen.append((i, round(float(tot.max()), 3), round(float(tot.max() - 3.0), 3), round(float(tot.max() - 5.0), 3)))
        print("  row", i, "max_tot", seen[-1][1], "over_3kw", seen[-1][2], "over_5kw", seen[-1][3], flush=True)
        if len(seen) >= 5:
            break
    over_cap = sum(1 for x in seen if x[2] > 1e-6)
    over_pmax = sum(1 for x in seen if x[3] > 1e-6)
    print("COMBI_4942 (first 5 combi rows, cap=3 kW on 5 kW pump):", json.dumps({"over_cap_3kw": over_cap, "over_pmax_5kw": over_pmax, "rows": seen}), flush=True)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "cooling"):
        check_cooling()
    if mode in ("all", "4942"):
        check_combi_cap_4942()
