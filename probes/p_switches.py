"""Every sensor against every switch: with one function off, is a sensor still named when it is dead though its value now moves nothing?

Arg: the tree. House: every function on. Then one function off at a time. Per slot two values and a dead sensor, two cycles without a solve (p_off2.house).
Printed: the slots that move something with everything on, move nothing (plan and published data) with the function off, and are still named when dead.
A slot that moves nothing even with everything on is listed once, as this probe cannot see its use.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_off2 as p  # noqa: E402

o, c, t = p.o, p.c, p.t
OTHER = {
    **o.OTHER, c.CONF_OUTDOOR_TEMP_ENTITY: "9.0", c.CONF_INDOOR_TEMP_ENTITY: "18.0", c.CONF_HEAT_PUMP_SWITCH_ENTITY: "off", c.CONF_POWER_ENTITY: "3200",
    c.CONF_ENERGY_ENTITY: "12399", c.CONF_HOUSE_POWER_ENTITY: "11000", c.CONF_HEAT_PUMP_MODE_ENTITY: "Hot water", c.CONF_HEAT_PUMP_DEFROST_ENTITY: "on",
    c.CONF_HEAT_PUMP_ONLINE_ENTITY: "off", c.CONF_HEAT_PUMP_FAULT_ENTITY: "on", c.CONF_FLOW_METER_ENTITY: "9", c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "52",
    c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "44", c.CONF_THERMAL_POWER_ENTITY: "9.0", c.CONF_HEAT_PUMP_DUTY_ENTITY: "dhw", c.CONF_HOUSE_FLOW_METER_ENTITY: "5",
    c.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "48", c.CONF_HOUSE_RETURN_TEMP_ENTITY: "22", c.CONF_SPACE_PUMP_ENTITY: "off", c.CONF_COP_ENTITY: "1.8",
    c.CONF_HEAT_ENERGY_ENTITY: "45999", c.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY: "on", c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "on", c.CONF_INDOOR_HUMIDITY_ENTITY: "85",
}
ON = {"mold_guard_enabled": True, "fuse_guard_enabled": True, "peak_guard_enabled": True, "peak_tariff_enabled": True, "fault_hold": True, "frost_hold": True,
      c.CONF_FREQ_CONTROL_MODE: "observe", "cop_learning_enabled": True, "curve_learning_enabled": True, "flow_curve_cop_enabled": True,
      "solar_aperture_learning_enabled": True, "internal_gains_learning_enabled": True, "capacity_curve_enabled": True, "immersion_feedback_enabled": True,
      "open_window_relax_enabled": True, "room_lift_enabled": True, c.CONF_COMPRESSOR_MODULATION: "modulating"}
OFF = (
    ("mould guard off (its default)", {"mold_guard_enabled": False}), ("fuse and peak guard off", {"fuse_guard_enabled": False, "peak_guard_enabled": False, "peak_tariff_enabled": False}),
    ("fault hold off", {"fault_hold": False}), ("frost hold off", {"frost_hold": False}), ("COP and curve learning off", {"cop_learning_enabled": False, "curve_learning_enabled": False, "flow_curve_cop_enabled": False}),
    ("aperture and gains learning off", {"solar_aperture_learning_enabled": False, "internal_gains_learning_enabled": False}), ("capacity curve off", {"capacity_curve_enabled": False}),
    ("immersion feedback off", {"immersion_feedback_enabled": False}), ("open window off", {"open_window_relax_enabled": False}), ("hot water off", {"dhw_enabled": False}),
    ("panels off", {"pv_enabled": False}), ("fee off", {c.CONF_GRID_FEE_MODE: "none"}), ("second source off", {c.CONF_HYBRID_SOURCE_ENABLED: False}),
    ("furnace off", {"wood_furnace_enabled": False}), ("fire detection off", {"external_heat_detection_enabled": False}), ("no room sources", {c.CONF_ROOM_SOURCE_A_KIND: "none", "room_source_b_kind": "none"}),
    ("valve none", {c.CONF_MIXING_VALVE_MODE: "none"}), ("one zone", {c.CONF_TWO_ZONE_MODE: "off"}), ("two zone groups", {c.CONF_TWO_ZONE_MODE: "off", c.CONF_ZONE_GROUPS: o.ZONES}),
    ("one zone group, no valve", {c.CONF_TWO_ZONE_MODE: "off", c.CONF_ZONE_GROUPS: o.ZONES[:1], c.CONF_MIXING_VALVE_MODE: "none"}), ("on/off pump", {c.CONF_COMPRESSOR_MODULATION: "on_off"}),
    ("one zone with radiators, no valve", {c.CONF_TWO_ZONE_MODE: "off", "emitter_type": "radiator", c.CONF_MIXING_VALVE_MODE: "none"}), ("everything above off", None),
)


def effects(settings):
    """{slot: (named when dead, fields of the plan moved, fields shown moved)} of one house."""
    live, out = p.house(settings, (), {}), {}
    for key in t.K:
        try:
            dead, other = p.house(settings, (), {key: None}), p.house(settings, (), {key: OTHER[key]})
        except Exception as err:  # noqa: BLE001
            out[key] = (f"RAISED {type(err).__name__}", {}, {})
            continue
        out[key] = (dead[2].get(key), {**p.moved(live[0], other[0]), **p.moved(live[0], dead[0])}, {**p.moved(live[1], other[1]), **p.moved(live[1], dead[1])})
    return out


def main():
    full = effects(ON)
    blind = [k for k, (_named, plan, shown) in full.items() if not plan and not shown]
    print("named when dead with everything on:", sum(bool(v[0]) for v in full.values()), "of", len(full), "| no effect seen with everything on:", blind, flush=True)
    everything = {k: v for _what, s in OFF if s for k, v in s.items()}
    for what, settings in OFF:
        now = effects({**ON, **(everything if settings is None else settings)})
        idle = {k: now[k][0] for k in now if now[k][0] and not now[k][1] and not now[k][2] and k not in blind}
        hushed = [k for k in now if full[k][0] and not now[k][0]]
        wrong = {k: p.show({**now[k][1]}, 2) for k in hushed if now[k][1]}
        print(f"{what}: STILL NAMED and moves nothing {idle or '-'} | no longer named {hushed or '-'} | of those the plan's inputs still move {wrong or '-'}", flush=True)


if __name__ == "__main__":
    main()
