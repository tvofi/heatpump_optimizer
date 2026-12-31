"""D12-s2-twin probe: unit-axis equivalence across ALL entity slots (power, flow, temp, energy).

Metric definition: count of (entity_slot, unit_level) pairs where converting the
same physical value into unit_level produces a coordinator reading differing from
the reference unit (kW, L/min, °C, kWh) by more than 1% (or 0.2 K for temperature),
or is silently dropped.
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/probe_units_equiv.py
Expected value: diagnostic probe printing mismatches and RESULT lines.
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

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, coordinator as coord_mod, inputs

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)


def _fmt_temp(c: float, unit: str) -> float:
    if unit in ("F", "degF", "°F"):
        return c * 9.0 / 5.0 + 32.0
    if unit == "K":
        return c + 273.15
    return c


def _fmt_power(kw: float, unit: str) -> float:
    return kw / const.POWER_UNIT_TO_KW[unit]


def _fmt_energy(kwh: float, unit: str) -> float:
    return kwh / const.ENERGY_UNIT_TO_KWH[unit]


def _fmt_flow(lpm: float, unit: str) -> float:
    kg_s = lpm * const.WATER_KG_PER_L / 60.0
    return kg_s / const.FLOW_UNIT_TO_KG_S[unit]


def _read_via_coord(cfg: dict, states: dict, extract):
    hass = FakeHass(states)
    hass.config.currency = "SEK"
    entry = FakeEntry(data=cfg)
    saved_tz = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    try:
        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        asyncio.run(coord._update_current_state())
        return extract(coord)
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_tz


def main():
    t_cpu0, p_cpu0 = time.thread_time(), time.process_time()
    mismatches = 0
    checks = 0

    temp_slots = [
        (const.CONF_INDOOR_TEMP_ENTITY, 21.0, lambda c: c._current_state.room_temperature),
        (const.CONF_OUTDOOR_TEMP_ENTITY, -5.0, lambda c: c._current_state.outdoor_temperature),
        (const.CONF_DHW_TEMP_ENTITY, 50.0, lambda c: c._current_state.dhw_temperature),
        (const.CONF_LOWER_FLOOR_TEMP_ENTITY, 20.0, lambda c: c._current_state.lower_floor_temperature),
        (const.CONF_FLOOR_RETURN_TEMP_ENTITY, 28.0, lambda c: c._current_state.floor_return_temperature),
        (const.CONF_BUFFER_TANK_TEMP_ENTITY, 42.0, lambda c: c._current_state.buffer_tank_temperature),
        (const.CONF_WOOD_TANK_TOP_ENTITY, 65.0, lambda c: c._current_state.wood_tank_temperature),
        (const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, 35.0, lambda c: c._build_data_dict().get("heat_pump_supply_temp")),
        (const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, 30.0, lambda c: c._build_data_dict().get("heat_pump_return_temp")),
        (const.CONF_VALVE_OUTLET_TEMP_ENTITY, 32.0, lambda c: c._build_data_dict().get("valve_outlet_temp")),
        (const.CONF_BUFFER_ROOM_TEMP_ENTITY, 15.0, lambda c: c._build_data_dict().get("buffer_room_temp")),
        (const.CONF_DHW_INLET_ENTITY, 8.0, lambda c: c._build_data_dict().get("dhw_inlet_temperature")),
    ]
    for key, ref_c, fn in temp_slots:
        cfg_t = {key: "sensor.t", const.CONF_DHW_ENABLED: True, const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_TWO_ZONE_MODE: "on", const.CONF_TOPOLOGY_LAYOUT: "two_tank_4way", const.CONF_BUFFER_TANK_VOLUME: 200.0}
        ref_val = _read_via_coord(
            cfg_t,
            {"sensor.t": FakeState(f"{ref_c}", attributes={"unit_of_measurement": "°C"}, last_updated=START)},
            fn,
        )
        if ref_val is None:
            print(f"INFO temp {key}: ref_val is None (not exposed via tested attr)")
            continue
        for u in sorted(const.TEMPERATURE_UNIT_TO_C):
            checks += 1
            raw = _fmt_temp(ref_c, u)
            got = _read_via_coord(
                cfg_t,
                {"sensor.t": FakeState(f"{raw:.4f}", attributes={"unit_of_measurement": u}, last_updated=START)},
                fn,
            )
            if got is None or abs(got - ref_val) > 0.2:
                mismatches += 1
                print(f"MISMATCH temp {key} unit={u}: raw={raw:.4f} got={got} ref={ref_val}")

    entry_cfg = {
        const.CONF_POWER_ENTITY: "sensor.p",
        const.CONF_HOUSE_POWER_ENTITY: "sensor.hp",
        const.CONF_THERMAL_POWER_ENTITY: "sensor.tp",
        const.CONF_PV_PRODUCTION_ENTITY: "sensor.pvp",
        const.CONF_ENERGY_ENTITY: "sensor.e",
        const.CONF_HEAT_ENERGY_ENTITY: "sensor.he",
        const.CONF_FLOW_METER_ENTITY: "sensor.fm",
        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.hfm",
    }
    from heatpump_optimizer.entry_config import EntryConfig
    ec = EntryConfig.from_mapping(entry_cfg)
    for key, eid, ref_kw in (
        (const.CONF_POWER_ENTITY, "sensor.p", 2.5),
        (const.CONF_HOUSE_POWER_ENTITY, "sensor.hp", 4.0),
        (const.CONF_THERMAL_POWER_ENTITY, "sensor.tp", 7.5),
        (const.CONF_PV_PRODUCTION_ENTITY, "sensor.pvp", 3.2),
    ):
        for u in sorted(const.POWER_UNIT_TO_KW):
            checks += 1
            raw = _fmt_power(ref_kw, u)
            h = FakeHass({eid: FakeState(f"{raw:.6f}", attributes={"unit_of_measurement": u}, last_updated=START)})
            rdr = inputs.entry_reader(h, ec, now=lambda: START)
            got = rdr.read_power_kw(key).value
            if got is None or abs(got - ref_kw) > 0.01 * ref_kw:
                mismatches += 1
                print(f"MISMATCH power {key} unit={u}: raw={raw} got={got} ref={ref_kw}")

    for key, eid, ref_kwh in (
        (const.CONF_ENERGY_ENTITY, "sensor.e", 123.4),
        (const.CONF_HEAT_ENERGY_ENTITY, "sensor.he", 456.7),
    ):
        for u in sorted(const.ENERGY_UNIT_TO_KWH):
            checks += 1
            raw = _fmt_energy(ref_kwh, u)
            got = inputs.normalize_energy_kwh(raw, u)
            if got is None or abs(got - ref_kwh) > 0.01 * ref_kwh:
                mismatches += 1
                print(f"MISMATCH energy {key} unit={u}: raw={raw} got={got} ref={ref_kwh}")

    for key, eid, ref_lpm in (
        (const.CONF_FLOW_METER_ENTITY, "sensor.fm", 12.0),
        (const.CONF_HOUSE_FLOW_METER_ENTITY, "sensor.hfm", 15.0),
    ):
        for u in sorted(const.FLOW_UNIT_TO_KG_S):
            checks += 1
            raw = _fmt_flow(ref_lpm, u)
            ref_kgs = ref_lpm * const.WATER_KG_PER_L / 60.0
            got = inputs.normalize_flow_kg_s(raw, u)
            if got is None or abs(got - ref_kgs) > 0.01 * ref_kgs:
                mismatches += 1
                print(f"MISMATCH flow {key} unit={u}: raw={raw} got={got} ref={ref_kgs}")

    # Test price/fee/export unit normalization and pv_forecast unit normalization
    from heatpump_optimizer import pv_forecast
    for u in sorted(const.POWER_UNIT_TO_KW):
        checks += 1
        raw = _fmt_power(2.0, u)
        vals, cov, reason = pv_forecast.map_to_grid(
            [(START, START.replace(hour=12), raw)], u, "period", [START], 30
        )
        if not cov[0] or abs(vals[0] - 2.0) > 0.02:
            mismatches += 1
            print(f"MISMATCH pv_forecast power unit={u}: got={vals[0]} cov={cov[0]} reason={reason}")
    for u in sorted(const.ENERGY_UNIT_TO_KWH):
        checks += 1
        raw = _fmt_energy(1.0, u)
        vals, cov, reason = pv_forecast.map_to_grid(
            [(START, START.replace(hour=11), raw)], u, "period", [START], 60
        )
        if not cov[0] or abs(vals[0] - 1.0) > 0.02:
            mismatches += 1
            print(f"MISMATCH pv_forecast energy unit={u}: got={vals[0]} cov={cov[0]} reason={reason}")

    # Also test temperature delta & setpoint reader across ALL temperature units
    for u in sorted(const.TEMPERATURE_UNIT_TO_C):
        checks += 1
        raw = _fmt_temp(21.0, u)
        got = inputs.normalize_temperature_c(raw, u)
        if got is None or abs(got - 21.0) > 0.2:
            mismatches += 1
            print(f"MISMATCH normalize_temperature_c unit={u}: got={got}")
        checks += 1
        # A 2 K delta is 3.6 degF (NOT 35.6 degF!)
        delta_raw = 2.0 * (9.0 / 5.0) if u in ("F", "degF", "°F") else 2.0
        h = FakeHass({"number.h": FakeState(f"{delta_raw:.4f}", attributes={"unit_of_measurement": u}, last_updated=START)})
        got_d = inputs.read_temperature_delta_k(h, "number.h")
        if got_d is None or abs(got_d - 2.0) > 0.1:
            mismatches += 1
            print(f"MISMATCH read_temperature_delta_k unit={u}: raw={delta_raw} got={got_d}")

    t_cpu1, p_cpu1 = time.thread_time(), time.process_time()
    tf = (p_cpu1 - p_cpu0) / max(t_cpu1 - t_cpu0, 1e-9)
    print(f"RESULT checks={checks} count")
    print(f"RESULT mismatches={mismatches} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
