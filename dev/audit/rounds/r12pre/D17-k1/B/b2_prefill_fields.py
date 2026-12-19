"""D17-k1 B2: every Pre-fill page field suggests what its help text says it
reads, the kept suggestions save, and the coordinator built from the saved
entry runs with them.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b2_prefill_fields.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.

Oracle: strings.json options.step.modbus_prefill.data_description.<field>
(register, scale and formula per field; "suggested only while this slot is
empty"), computed here from the register values this harness sets, before
reading modbus_prefill.py.
Metrics:
  suggest_mismatch = fields whose rendered suggested_value differs from the oracle
  saved_mismatch   = fields kept on the save but absent or different in entry.options
  coord_mismatch   = saved fields whose EntryConfig value on a coordinator built
                     from the saved entry (a restart) differs from what was saved
  filled_slot_suggested = entity slots already set that were suggested anyway
  two_zone_valve_ok = 1 when mixing_valve_write_target_kind is suggested on a
                     two-zone entry and not on a single-zone one
Expected 0/0/0/0/1. --perturb sets register 714 (anti-legionella days) to 7 days
in the states but keeps the oracle at 3 days: suggest_mismatch must become 1.
"""
import asyncio
import sys

sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/B")
from _common import FakeEntry, FakeHass, FakeState, const, options_flow, submit, tail  # noqa: E402

from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

PERTURB = "--perturb" in sys.argv
C = const
MON_WED_FRI = (1 << 7) | (1 << 5) | (1 << 3)
REG = {404: 530, 405: 650, 406: 440, 518: 22 * 256 + 30, 519: 6 * 256,
       601: 3, 711: 0b11111110, 712: 5 * 256 + 30, 713: 7 * 256 + 15,
       714: (0b11111110 if PERTURB else MON_WED_FRI), 4109: 0}
CAPACITY_KW = 9.1
P = "hp"
NAMED = {
    C.CONF_OUTDOOR_TEMP_ENTITY: f"sensor.{P}_outdoor_air_temperature",
    C.CONF_DHW_TEMP_ENTITY: f"sensor.{P}_dhw_tank_temperature",
    C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: f"sensor.{P}_leaving_water_temperature_t1",
    C.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: f"sensor.{P}_entering_water_temperature_tw_in",
    C.CONF_COMPRESSOR_FREQ_SENSOR: f"sensor.{P}_actual_compressor_frequency",
    C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: f"binary_sensor.{P}_night_mode_frequency_reduction_active",
    C.CONF_HEAT_PUMP_FAULT_ENTITY: f"binary_sensor.{P}_alarm",
}
# The oracle, from the help text: x0.1 for 0194H/0195H/0196H; hour*256+minute;
# 7 // days rounded down; capacity / nominal COP in force (3.5 default);
# flow when 100DH reads water temperature control (0).
ORACLE = {
    C.CONF_DHW_SETPOINT: 53.0, C.CONF_DHW_LEGIONELLA_TEMP: 65.0, C.CONF_DHW_MIN_TEMP: 44.0,
    C.CONF_DHW_WINDOWS: "05:30-07:15", C.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: float(7 // 3),
    C.CONF_SILENT_MODE_WINDOWS: "22:30-06:00",
    C.CONF_HEAT_PUMP_MAX_POWER: round(CAPACITY_KW / 3.5, 1),
    C.CONF_SPACE_SETPOINT_UNIT: "flow",
    **NAMED,
}


def states():
    s = {f"sensor.{P}_gchv_r{a}_{a:04x}h": FakeState(str(v)) for a, v in REG.items()}
    s[f"sensor.{P}_unit_capacity"] = FakeState(str(CAPACITY_KW))
    for eid in NAMED.values():
        s[eid] = FakeState("off" if eid.startswith("binary_sensor") else "40.0")
    s["sensor.indoor"] = FakeState("21.0")
    return s


def suggested(result):
    out = {}
    for marker in result["data_schema"].schema:
        key = str(getattr(marker, "schema", marker))
        sv = (getattr(marker, "description", None) or {}).get("suggested_value")
        if sv is not None:
            out[key] = sv
    return out


async def preview(data):
    entry = FakeEntry(data=data)
    hass = FakeHass(states=states())
    hass.config_entries.entries.append(entry)
    flow = options_flow(entry, hass)
    await flow.async_step_modbus_prefill(None)
    res = await submit(flow, "modbus_prefill", {C.CONF_MODBUS_PREFILL_PREFIX: P})
    return flow, entry, hass, res


async def main():
    data = {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}
    flow, entry, hass, res = await preview(data)
    got = suggested(res)
    mism = {k: (v, got.get(k)) for k, v in ORACLE.items() if got.get(k) != v}
    print(f"# suggestions mismatched: {mism}")
    print(f"RESULT suggest_mismatch={len(mism)}")
    keep = {k: v for k, v in got.items()}
    keep[C.CONF_SILENT_MODE_FRACTION] = 0.7  # a kept schedule needs a fraction under 1.0
    keep[C.CONF_AFTER_SAVE] = C.AFTER_SAVE_MENU
    saved_res = await submit(flow, "modbus_prefill", keep)
    print(f"# save -> {saved_res.get('type')}/{saved_res.get('step_id')} errors={saved_res.get('errors')}")
    kept = {k: v for k, v in keep.items() if k != C.CONF_AFTER_SAVE}
    smis = {k: (v, entry.options.get(k)) for k, v in kept.items() if entry.options.get(k) != v}
    print(f"# saved mismatched: {smis}; prefix stored={entry.options.get(C.CONF_MODBUS_PREFILL_PREFIX)!r}")
    print(f"RESULT saved_mismatch={len(smis)}")
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=entry.data, options=entry.options))
    cfg = coord.effective_config
    def read(k):
        try:
            return getattr(cfg, k) if hasattr(cfg, k) else cfg[k]
        except Exception as err:  # noqa: BLE001
            return f"<{err!r}>"
    cmis = {k: (v, read(k)) for k, v in kept.items() if read(k) != v}
    wins = list(coord._thermal_params.dhw_windows)
    print(f"# coordinator dhw windows in force: {wins}; dhw_enabled={coord._thermal_params.dhw_enabled}")
    print(f"# coordinator mismatched: {cmis}")
    print(f"RESULT coord_mismatch={len(cmis)}")
    # Slots already set are not suggested.
    filled = {**data, **{k: f"sensor.mine_{i}" for i, k in enumerate(NAMED)}}
    _, _, _, res2 = await preview(filled)
    again = [k for k in NAMED if k in suggested(res2)]
    print(f"RESULT filled_slot_suggested={len(again)}")
    _, _, _, single = await preview(data)
    _, _, _, double = await preview({**data, C.CONF_TWO_ZONE_MODE: "on"})
    ok = (C.CONF_MIXING_VALVE_WRITE_TARGET_KIND not in suggested(single)
          and suggested(double).get(C.CONF_MIXING_VALVE_WRITE_TARGET_KIND) == "flow")
    print(f"RESULT two_zone_valve_ok={int(ok)}")
    print(f"# notes: {res.get('description_placeholders', {}).get('backup_heater_type')!r} heater type (601 set to 3)")
    # The prefix "is saved only when the package was found under it".
    stored = {}
    for prefix in ("wp", P):
        entry2 = FakeEntry(data=dict(data))
        hass2 = FakeHass(states={k.replace(f".{P}_", f".{prefix}_") if prefix == P else k: v
                                 for k, v in states().items()} if prefix == P else {"sensor.indoor": FakeState("21.0")})
        hass2.config_entries.entries.append(entry2)
        flow2 = options_flow(entry2, hass2)
        await flow2.async_step_modbus_prefill(None)
        await submit(flow2, "modbus_prefill", {C.CONF_MODBUS_PREFILL_PREFIX: prefix})
        await submit(flow2, "modbus_prefill", {C.CONF_AFTER_SAVE: C.AFTER_SAVE_MENU})
        stored[prefix] = entry2.options.get(C.CONF_MODBUS_PREFILL_PREFIX)
    print(f"# prefix stored: found-nothing 'wp' -> {stored['wp']!r}; found default 'hp' -> {stored[P]!r} (the default, omitted as unchanged)")
    print(f"RESULT prefix_stored_without_package={int(stored['wp'] is not None)}")


asyncio.run(main())
tail()
