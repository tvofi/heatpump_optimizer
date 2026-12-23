"""b8-61/b8-63: a set-point entity with max 55 and a disinfection temperature of 60.
Run from the export root: PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/exec_setpoint.py"""
import sys as _s; _s.path.insert(0, __file__.rsplit('/', 1)[0]); import checkenv  # noqa: F401  thread pin and closing RESULT lines
import asyncio, json, logging, sys
from datetime import datetime, timezone
from pathlib import Path
sys.dont_write_bytecode = True
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from plants import _LC_DATA
from heatpump_optimizer import repairs, setpoint_check
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord

DE = json.loads(Path("custom_components/heatpump_optimizer/translations/de.json").read_text("utf-8"))
STEP = DE["issues"]["dhw_setpoint_below_disinfection"]["fix_flow"]["step"]["confirm"]


async def run(name, entity_max, hard_max=None):
    attrs = {"min": 35, "max": entity_max, "step": 1, "unit_of_measurement": "°C"}
    hass = FakeHass({"number.dhw_set": FakeState("50", attributes=attrs),
                     "sensor.dhw": FakeState("48", unit="°C", last_updated=datetime.now(timezone.utc))})
    written = []

    async def set_value(call):
        written.append(call.data["value"])
        hass.states.set("number.dhw_set", FakeState(str(call.data["value"]), attributes=attrs))
    hass.services.async_register("number", "set_value", set_value)
    coord = Coord(hass, FakeEntry(data={
        **_LC_DATA, "dhw_temp_entity": "sensor.dhw", "dhw_tank_volume": 200.0,
        "dhw_setpoint_entity": "number.dhw_set", "dhw_legionella_enabled": True,
        "dhw_legionella_temperature": 60.0}, entry_id=name))
    params = coord.thermal_params
    print(f"RESULT {name}_disinfection_temp={params.dhw_disinfection_temp} degC")
    print(f"RESULT {name}_tank_hard_max={params.dhw_hard_max_temp} degC")
    setpoint_check.evaluate(coord)
    issue = next(i for i in hass.issues if i[1] == setpoint_check.ISSUE_DHW)
    flow = await repairs.async_create_fix_flow(hass, issue[1], issue[2]["data"])
    flow.hass, flow.data = hass, issue[2]["data"]
    form = await flow.async_step_init()
    ph = form["description_placeholders"]
    print(f"RESULT {name}_placeholders={ph} text")
    print(f"RESULT {name}_title_de='{STEP['title'].format(**ph)}' text")
    print(f"RESULT {name}_description_de='{STEP['description'].format(**ph)}' text")
    await flow.async_step_confirm({})
    print(f"RESULT {name}_written={written} degC")
    setpoint_check.evaluate(coord)
    left = any(i[1] == setpoint_check.ISSUE_DHW for i in hass.issues)
    print(f"RESULT {name}_issue_after_fix={left} bool")


async def main():
    await run("max55", 55)
    await run("null_max70", 70)

asyncio.run(main())
