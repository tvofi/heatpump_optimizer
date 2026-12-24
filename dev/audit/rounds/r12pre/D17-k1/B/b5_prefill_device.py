"""D17-k1 B5: the Pre-fill page's device route (prefill_device) suggests the
device's fault alarm and fault description, they save, and the coordinator and
fault record built from the saved entry use them.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b5_prefill_device.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.

Oracle: strings.json options.step.modbus_prefill.data_description.prefill_device
("Pick the heat pump's own device to read its entities instead of a Modbus
package"), .heat_pump_fault_entity ("the Tuya integration's Fault Alarm ...
suggested only while this slot is empty"), .heat_pump_fault_text_entities ("the
Tuya integration's Fault Description ... Each fault's codes, start and end are
then kept for Download diagnostics").
Device: tests/fixtures/tuya_heat_pump_000004k4z6.json (Rotenso Windmi), seeded in the
stub registries as tests/config_flow_steps.py `_g7b_seed` does.
Metrics:
  device_suggests_fault = 1 when both fault slots are suggested with the device's entities
  saved_fault_slots     = fault slots stored after the save (0..2)
  coord_fault_slots     = fault slots the coordinator built from the saved entry reads (0..2)
  fault_rows            = fault_log rows (open + closed) after the description reads "E5" then "OK"
  fault_rows_after_restart = closed rows a fresh record loads after fault_log.async_close (the unload save)
--perturb: the entry already holds a fault text entity, so the description is
not suggested: device_suggests_fault -> 0.
"""
import asyncio
import json
import sys

sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/B")
from _common import FakeEntry, FakeHass, FakeState, config_flow, const, options_flow, submit, tail  # noqa: E402

from heatpump_optimizer import fault_log  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from homeassistant.helpers import device_registry as dr  # noqa: E402
from homeassistant.helpers import entity_registry as er  # noqa: E402

PERTURB = "--perturb" in sys.argv
FIX = json.load(open("tests/fixtures/tuya_heat_pump_000004k4z6.json"))
DEV = "dev_rotenso"
ALARM = "binary_sensor.rotenso_windmi_fault_alarm"
DESC = "sensor.rotenso_windmi_fault_description"
C = const


def seed(hass):
    dr.async_get(hass).add(DEV, name=FIX["device_name"])
    reg = er.async_get(hass)
    for row in FIX["records"]:
        reg.add(row["entity_id"], unique_id=row["unique_id"], device_id=DEV, platform="tuya_heat_pump",
                original_name=row["original_name"], original_device_class=row["device_class"],
                unit_of_measurement=row["unit"])
    hass.states.set(ALARM, FakeState("off"))
    hass.states.set(DESC, FakeState("OK"))
    hass.states.set("sensor.rotenso_windmi_dhw_tank_temperature", FakeState("48.0"))


def suggested(result):
    return {str(getattr(m, "schema", m)): (getattr(m, "description", None) or {}).get("suggested_value")
            for m in result["data_schema"].schema
            if (getattr(m, "description", None) or {}).get("suggested_value") is not None}


async def main():
    data = {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}
    if PERTURB:
        data[C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES] = ["sensor.mine"]
    entry = FakeEntry(data=data, entry_id="d17b5")
    hass = FakeHass(states={"sensor.indoor": FakeState("21.0")})
    hass.config_entries.entries.append(entry)
    seed(hass)
    flow = options_flow(entry, hass)
    await flow.async_step_modbus_prefill(None)
    preview = await submit(flow, "modbus_prefill", {config_flow._PREFILL_DEVICE: DEV})
    got = suggested(preview)
    print(f"# suggested: {sorted(got)}")
    ok = got.get(C.CONF_HEAT_PUMP_FAULT_ENTITY) == ALARM and got.get(C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES) == [DESC]
    print(f"RESULT device_suggests_fault={int(ok)}")
    keep = dict(got)
    keep.pop(C.CONF_SILENT_MODE_WINDOWS, None)
    keep[C.CONF_AFTER_SAVE] = C.AFTER_SAVE_MENU
    res = await submit(flow, "modbus_prefill", keep)
    print(f"# save -> {res.get('type')}/{res.get('step_id')} errors={res.get('errors')}")
    merged = {**entry.data, **entry.options}
    saved = int(merged.get(C.CONF_HEAT_PUMP_FAULT_ENTITY) == ALARM) + int(merged.get(C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES) == [DESC])
    print(f"RESULT saved_fault_slots={saved}")
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=entry.data, options=entry.options, entry_id="d17b5"))
    cfg = coord.effective_config
    cs = int(cfg.heat_pump_fault_entity == ALARM) + int(list(cfg.heat_pump_fault_text_entities) == [DESC])
    print(f"RESULT coord_fault_slots={cs}")
    await fault_log.async_setup(hass, coord.entry, EntryConfig.from_mapping(merged))
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace
    t0 = datetime.now(timezone.utc)
    for i, value in enumerate(("E5", "OK")):
        new = FakeState(value, last_updated=t0 + timedelta(seconds=20 * i))
        new.last_changed = t0 + timedelta(seconds=20 * i)
        hass.states.set(DESC, new)
        for ids, action in list(getattr(hass, "state_listeners", [])):
            if DESC in ids:
                action(SimpleNamespace(data={"entity_id": DESC, "new_state": new}))
    view = fault_log.diagnostics_view(coord.entry) or {}
    rows = len(view.get("episodes") or []) + (1 if view.get("open") else 0)
    print(f"# episodes={view.get('episodes')}")
    print(f"# fault view keys={sorted(view)} source={view.get('source')}")
    print(f"RESULT fault_rows={rows}")
    # Across a restart: close (the unload's save), then a fresh record on a new hass.
    await fault_log.async_close(coord.entry)
    for task in list(getattr(hass, "_tasks", [])):
        await task
    hass2 = FakeHass(states={DESC: FakeState("OK"), ALARM: FakeState("off")})
    entry2 = FakeEntry(data=entry.data, options=entry.options, entry_id="d17b5")
    await fault_log.async_setup(hass2, entry2, EntryConfig.from_mapping(merged))
    view2 = fault_log.diagnostics_view(entry2) or {}
    print(f"RESULT fault_rows_after_restart={len(view2.get('episodes') or [])}")


asyncio.run(main())
tail()
