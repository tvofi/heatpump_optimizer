#!/usr/bin/env python3
"""D12.M3/M5 generality ledger witness script (seat D12-s3-twin).

Exercises real production paths (probe_install, EntryConfig.from_mapping,
ThermalParameters.from_config, declared_modulation, flow_setpoint_driven,
quick_setup.stored_answers, inputs.InputReader + pump_signals.read, and
tests/profiles.py) across D12 heat-pump, hydronic, and profile axis levels.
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
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))

from custom_components.heatpump_optimizer import (
    const,
    inputs,
    pump_signals,
    quick_setup,
    thermal_model,
)
from harness import FakeEntry, FakeHass, FakeState, Results
import profiles

T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


def _merged(entry: FakeEntry) -> dict[str, object]:
    return {**entry.data, **entry.options}


def _reader(cfg: dict[str, object]) -> inputs.InputReader:
    states = {
        "sensor.hp_online": FakeState("on"),
        "sensor.hp_backup": FakeState("off"),
        "sensor.hp_duty": FakeState("heat"),
        "sensor.hp_mode": FakeState("heat"),
        "sensor.hp_defrost": FakeState("off"),
        "sensor.hp_fault": FakeState("off"),
        "sensor.hp_booster": FakeState("off"),
        "sensor.hp_cap_lim": FakeState("off"),
    }
    return inputs.InputReader(FakeHass(states), cfg, now=T0)


def main() -> int:
    r = Results("d12_s3_ledger")

    # 1. compressor_modulation (auto, modulating, on_off)
    for level in ("auto", "modulating", "on_off"):
        e = FakeEntry({const.CONF_COMPRESSOR_MODULATION: level}, {
            const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq",
            const.CONF_FREQ_CONTROL_MODE: "control",
            const.CONF_POWER_ENTITY: "sensor.hp_power",
        })
        cfg = _merged(e)
        cap = thermal_model.probe_install(cfg)
        decl = thermal_model.declared_modulation(cfg)
        r.check(
            f"mod_{level}",
            cap is not None,
            f"decl={decl}|on_off={cap.on_off}|cdc={cap.can_duty_cycle()}",
        )

    # 2. pump_duty_mode (control, observe, off)
    for level in ("control", "observe", "off"):
        e = FakeEntry({
            const.CONF_PUMP_DUTY_MODE: level,
            const.CONF_SPACE_SETPOINT_ENTITY: "number.hp_flow",
            const.CONF_SPACE_SETPOINT_UNIT: "flow",
        })
        cfg = _merged(e)
        ec = thermal_model.EntryConfig.from_mapping(cfg)
        r.check(
            f"duty_{level}",
            ec.pump_duty_mode in const.PUMP_DUTY_MODES,
            f"mode={ec.pump_duty_mode}|fsd={thermal_model.flow_setpoint_driven(cfg)}",
        )

    # 3. heat_curve_target_kind (offset, persistent)
    for level in ("offset", "persistent"):
        e = FakeEntry({
            const.CONF_HEAT_CURVE_TARGET_KIND: level,
            const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.hp_curve",
        })
        ec = thermal_model.EntryConfig.from_mapping(_merged(e))
        r.check(f"curve_kind_{level}", bool(ec.heat_curve_target_kind), f"kind={ec.heat_curve_target_kind}")

    # 4. space_setpoint_unit (flow, indoor, return)
    for level in ("flow", "indoor", "return"):
        e = FakeEntry({
            const.CONF_SPACE_SETPOINT_UNIT: level,
            const.CONF_SPACE_SETPOINT_ENTITY: "number.hp_flow",
            const.CONF_PUMP_DUTY_MODE: "control",
        })
        cfg = _merged(e)
        ec = thermal_model.EntryConfig.from_mapping(cfg)
        r.check(
            f"sp_unit_{level}",
            bool(ec.space_setpoint_unit),
            f"unit={ec.space_setpoint_unit}|fsd={thermal_model.flow_setpoint_driven(cfg)}",
        )

    # 5. two_zone_mode (auto, off, on)
    for level in ("auto", "off", "on"):
        e = FakeEntry({const.CONF_TWO_ZONE_MODE: level})
        cfg = _merged(e)
        tp = thermal_model.ThermalParameters.from_config(cfg)
        r.check(
            f"two_zone_{level}",
            tp is not None,
            f"mode={cfg.get(const.CONF_TWO_ZONE_MODE)}|tz={tp.two_zone_enabled}",
        )

    # 6. mixing_valve_mode (manual, none, smart_read, smart_write)
    for level in ("manual", "none", "smart_read", "smart_write"):
        e = FakeEntry({const.CONF_MIXING_VALVE_MODE: level})
        tp = thermal_model.ThermalParameters.from_config(_merged(e))
        r.check(f"valve_mode_{level}", tp is not None, f"vm={tp.mixing_valve_mode}")

    # 7. valve_write_target (flow, indoor)
    for level in ("flow", "indoor"):
        e = FakeEntry({const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: level})
        ec = thermal_model.EntryConfig.from_mapping(_merged(e))
        r.check(f"valve_target_{level}", bool(ec.mixing_valve_write_target_kind), f"vt={ec.mixing_valve_write_target_kind}")

    # 8. combi_tank (external_station, internal_coil, tank_in_tank)
    for level in ("external_station", "internal_coil", "tank_in_tank"):
        e = FakeEntry({
            const.CONF_DHW_COMBI_TANK_ENABLED: True,
            const.CONF_DHW_COMBI_TANK_TYPE: level,
            const.CONF_BUFFER_TANK_VOLUME: 500.0,
            const.CONF_DHW_ENABLED: True,
        })
        migrated = thermal_model.store_as_two_tanks(_merged(e))
        r.check(
            f"combi_{level}",
            isinstance(migrated, dict),
            f"cs={migrated.get(const.CONF_COMBI_STORE)}|kind={migrated.get(const.CONF_DHW_COMBI_TANK_TYPE)}",
        )

    # 9. layout (5 levels)
    for level in ("no_valve", "single_tank_valve", "slab_shunt", "two_tank_4way", "valve_upper_direct_slab"):
        e = FakeEntry({const.CONF_TOPOLOGY_LAYOUT: level})
        tp = thermal_model.ThermalParameters.from_config(_merged(e))
        r.check(f"layout_{level}", tp is not None, f"lay={tp.topology_layout}")

    # 10. Probe-install binary entity axes (present & absent)
    probe_axes = (
        ("CONF_COMPRESSOR_FREQ_ENTITY", const.CONF_COMPRESSOR_FREQ_ENTITY, "number.hp_freq"),
        ("CONF_HEAT_PUMP_SWITCH_ENTITY", const.CONF_HEAT_PUMP_SWITCH_ENTITY, "switch.hp"),
        ("CONF_SPACE_SETPOINT_ENTITY", const.CONF_SPACE_SETPOINT_ENTITY, "number.hp_flow"),
        ("CONF_POWER_ENTITY", const.CONF_POWER_ENTITY, "sensor.hp_power"),
        ("CONF_HEAT_ENERGY_ENTITY", const.CONF_HEAT_ENERGY_ENTITY, "sensor.hp_heat_kwh"),
        ("CONF_ENERGY_ENTITY", const.CONF_ENERGY_ENTITY, "sensor.hp_energy_kwh"),
        ("CONF_THERMAL_POWER_ENTITY", const.CONF_THERMAL_POWER_ENTITY, "sensor.hp_thermal_kw"),
        ("CONF_COP_ENTITY", const.CONF_COP_ENTITY, "sensor.hp_cop"),
        ("CONF_FLOW_METER_ENTITY", const.CONF_FLOW_METER_ENTITY, "sensor.hp_flow_lpm"),
        ("CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY", const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, "sensor.hp_supply"),
        ("CONF_HEAT_PUMP_RETURN_TEMP_ENTITY", const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, "sensor.hp_return"),
    )
    for axis, key, eid in probe_axes:
        for state in ("absent", "present"):
            data = {key: eid} if state == "present" else {}
            if axis in ("CONF_FLOW_METER_ENTITY", "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY", "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY"):
                # Populate the sibling two flow_heat keys so toggling this one moves cap.flow_heat.
                for _sa, sk, seid in probe_axes[-3:]:
                    if sk != key:
                        data[sk] = seid
            e = FakeEntry(data, {})
            cfg = _merged(e)
            cap = thermal_model.probe_install(cfg)
            ec = thermal_model.EntryConfig.from_mapping(cfg)
            r.check(
                f"{axis}_{state}",
                cap is not None,
                (
                    f"writes={sorted(cap.writes)}|mp={cap.measured_power}|fh={cap.flow_heat}|"
                    f"hc={cap.heat_counter}|ec={cap.electric_counter}|mh={cap.measured_heat}|"
                    f"cop={cap.cop_sensor}|ent={cfg.get(key)}|raw={ec.raw.get(key)}"
                ),
            )

    # 11. EntryConfig / quick_setup entity axes (present & absent)
    ec_axes = (
        ("CONF_HEAT_CURVE_DISPLACE_ENTITY", const.CONF_HEAT_CURVE_DISPLACE_ENTITY, "number.hp_curve", "heat_curve_displace_entity"),
        ("CONF_DHW_SETPOINT_ENTITY", const.CONF_DHW_SETPOINT_ENTITY, "number.hp_dhw_sp", "dhw_setpoint_entity"),
        ("CONF_DHW_TEMP_ENTITY", const.CONF_DHW_TEMP_ENTITY, "sensor.hp_dhw", "dhw_temp_entity"),
        ("CONF_HEAT_PUMP_MODE_ENTITY", const.CONF_HEAT_PUMP_MODE_ENTITY, "sensor.hp_mode", "heat_pump_mode_entity"),
        ("CONF_HEAT_PUMP_DEFROST_ENTITY", const.CONF_HEAT_PUMP_DEFROST_ENTITY, "sensor.hp_defrost", "heat_pump_defrost_entity"),
        ("CONF_HEAT_PUMP_FAULT_ENTITY", const.CONF_HEAT_PUMP_FAULT_ENTITY, "sensor.hp_fault", "heat_pump_fault_entity"),
        ("CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY", const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, "sensor.hp_booster", "heat_pump_dhw_booster_entity"),
        ("CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY", const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, "sensor.hp_cap_lim", "heat_pump_capacity_limited_entity"),
    )
    for axis, key, eid, field in ec_axes:
        for state in ("absent", "present"):
            e = FakeEntry({key: eid} if state == "present" else {}, {})
            ec = thermal_model.EntryConfig.from_mapping(_merged(e))
            r.check(f"{axis}_{state}", ec is not None, f"val={getattr(ec, field)}")

    # 12. Wood tank probe axes via quick_setup.stored_answers
    for axis, key, eid in (
        ("CONF_WOOD_TANK_TOP_ENTITY", const.CONF_WOOD_TANK_TOP_ENTITY, "sensor.wt_top"),
        ("CONF_WOOD_TANK_BOTTOM_ENTITY", const.CONF_WOOD_TANK_BOTTOM_ENTITY, "sensor.wt_bot"),
    ):
        for state in ("absent", "present"):
            e = FakeEntry({key: eid} if state == "present" else {}, {})
            sa = quick_setup.stored_answers(_merged(e))
            r.check(f"{axis}_{state}", isinstance(sa, dict), f"wb={sa.get(quick_setup.FIELD_WOOD_BUFFER_TANK)}")

    # 13. Pump signals entity axes via inputs.InputReader + pump_signals.read
    for axis, key, eid in (
        ("CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY", const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, "sensor.hp_backup"),
        ("CONF_HEAT_PUMP_DUTY_ENTITY", const.CONF_HEAT_PUMP_DUTY_ENTITY, "sensor.hp_duty"),
        ("CONF_HEAT_PUMP_ONLINE_ENTITY", const.CONF_HEAT_PUMP_ONLINE_ENTITY, "sensor.hp_online"),
    ):
        for state in ("absent", "present"):
            e = FakeEntry({key: eid} if state == "present" else {}, {})
            rdr = _reader(_merged(e))
            sig = pump_signals.read(rdr)
            rd = rdr.health.readings.get(key)
            r.check(
                f"{axis}_{state}",
                sig is not None,
                f"ent={None if rd is None else rd.entity_id}|prob={None if rd is None else rd.problem}|online={sig.online}|duty={sig.duty}|bk={sig.as_dict().get('backup_heater')}",
            )

    # 14. price_shape (8 levels) & climate (5 levels)
    for level in (
        "flat",
        "shoulder",
        "summer_negative",
        "summer_typical",
        "winter_extreme",
        "winter_moderate",
        "winter_narrow",
        "winter_typical",
    ):
        arr = profiles.prices(level, T0)
        r.check(f"price_{level}", len(arr) > 0, f"n={len(arr)}|sum={sum(float(x) for x in arr):.3f}")

    for level in ("shoulder", "summer_cool", "summer_warm", "winter_cold", "winter_mild"):
        out, _w, _rn, _s = profiles.weather(level, T0)
        r.check(f"climate_{level}", len(out) > 0, f"n={len(out)}|sum={sum(float(x) for x in out):.2f}")

    print(r.summary() if hasattr(r, "summary") else f"DONE {len(r.results) if hasattr(r, 'results') else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
