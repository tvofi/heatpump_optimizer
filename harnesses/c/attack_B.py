"""Adversary for the config_flow dhw suggestion patch. Run from the root of the tree under test (main or patched):
python3 <this file>. Prints what the Hot water page suggests and stores per walk, and the pump writes that follow.
Exit 1 = hot water is stored ON for a walk that chose no tank sensor, or an untick / stored no is overridden."""
import os, sys
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"): os.environ[_k] = "1"
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.abspath(p) for p in ("tests/hastub", "tests", "custom_components")]
sys.argv = sys.argv[:1]
import asyncio, datetime as dt, logging, math
logging.disable(logging.CRITICAL)
from heatpump_optimizer import const, config_flow
from heatpump_optimizer.thermal_model import ThermalParameters
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from harness import FakeHass, FakeState, FakeEntry
KEY = const.CONF_DHW_ENABLED
bad = []
# Local helpers: importing tests/config_flow_steps.py would run its whole suite.
FIRST = {const.CONF_TIBBER_TOKEN: "tok-a", const.CONF_WEATHER_ENTITY: "weather.home"}

class Reply:
    status = 200
    async def json(self): return {"data": {"viewer": {"name": "Home"}}}
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False

class Session:
    def post(self, *a, **k): return Reply()

def fresh_flow(data=None):
    flow = config_flow.HeatPumpOptimizerConfigFlow(); flow.hass = FakeHass(); flow._data.update(data or {})
    return flow

async def submit(flow, step, answers):
    return await getattr(flow, f"async_step_{step}")(dict(answers))

def shown_values(result):
    out = {}
    def walk(schema):
        for marker, widget in schema.schema.items():
            if hasattr(widget, "schema") and hasattr(widget.schema, "schema"): walk(widget.schema); continue
            d = getattr(marker, "description", None)
            if isinstance(d, dict) and "suggested_value" in d: out[str(marker.schema)] = d["suggested_value"]
            elif callable(getattr(marker, "default", None)): out[str(marker.schema)] = marker.default()
    walk(result["data_schema"])
    return out

async def first_screen(flow, sensors):
    result = await submit(flow, "user", {const.CONF_WEATHER_ENTITY: "weather.home"})
    if result.get("step_id") == "price_tibber":
        result = await submit(flow, "price_tibber", {const.CONF_TIBBER_TOKEN: "tok-a"})
    if result.get("step_id") == "user_sensors":
        await submit(flow, "user_sensors", {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump_a", **sensors})

async def walk(sensors, preset=None):
    flow = fresh_flow(preset)
    await first_screen(flow, sensors)
    result = await flow.async_step_temperature(None)
    for _ in range(8):
        if result.get("type") == "menu": result = await flow.async_step_thermal(None)
        elif result.get("step_id") != "dhw": result = await submit(flow, result["step_id"], shown_values(result))
    return flow, result

async def walks():
    config_flow.async_get_clientsession = lambda hass, verify_ssl=True: Session()
    for name, sensors, preset, allowed_on in (
        ("tank sensor", {const.CONF_DHW_TEMP_ENTITY: "sensor.tank"}, None, True),
        ("no sensor", {}, None, False),
        ("set-point entity only", {const.CONF_DHW_SETPOINT_ENTITY: "number.dhw"}, None, False),
        ("sensor cleared to None", {}, {const.CONF_DHW_TEMP_ENTITY: None}, False),
        ("quick setup said no, then manual pages", {const.CONF_DHW_TEMP_ENTITY: "sensor.tank"}, {KEY: False}, False),
    ):
        flow, page = await walk(sensors, preset)
        shown = shown_values(page)
        await submit(flow, "dhw", shown)
        stored = flow._data.get(KEY)
        print(f"walk {name}: suggested {shown.get(KEY)} stored {stored} planned {ThermalParameters.from_config(flow._data).dhw_enabled}")
        if stored and not allowed_on: bad.append(name)
    flow, page = await walk({const.CONF_DHW_TEMP_ENTITY: "sensor.tank"})
    refused = await submit(flow, "dhw", {**shown_values(page), KEY: False, const.CONF_DHW_WINDOWS: "nonsense"})
    again = shown_values(refused)
    await submit(flow, "dhw", {**again, const.CONF_DHW_WINDOWS: "06:00-08:00"})
    print(f"walk untick, refused page, resubmit: shown {again.get(KEY)} stored {flow._data.get(KEY)}")
    if flow._data.get(KEY) is not False: bad.append("untick lost")
    revisit = await flow.async_step_dhw(None)
    print("walk revisit after a stored no:", shown_values(revisit).get(KEY))

def pump_writes(enabled):
    """A display-only tank sensor: cold tank (35 degC), warm house, a heat pump switch. What is written to the pump?"""
    now = dt.datetime.now()
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    rows = [{"start": (day + dt.timedelta(hours=h)).isoformat(), "value": 1.0} for h in range(48)]
    hass = FakeHass({"sensor.price": FakeState("1.0", unit="SEK/kWh", attributes={"raw_today": rows[:24], "raw_tomorrow": rows[24:], "unit_of_measurement": "SEK/kWh"}),
                     "sensor.in": FakeState("24", unit="°C"), "sensor.out": FakeState("15", unit="°C"),
                     "sensor.tank": FakeState("35", unit="°C"), "switch.pump": FakeState("off")})
    cfg = {"weather_entity": "weather.home", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.price",
           const.CONF_INDOOR_TEMP_ENTITY: "sensor.in", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out",
           const.CONF_DHW_TEMP_ENTITY: "sensor.tank", const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump",
           const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_DHW_WINDOWS: "00:00-24:00", KEY: enabled}
    async def go():
        c = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
        await c._async_update_data()
        r = c._optimization_result
        return (round(sum(r.dhw_power_schedule or []) * c._opt_config.dt_hours, 2),
                [(d, s, (data or {}).get("entity_id")) for d, s, data in hass.services.calls if d != "weather"],
                c._current_action.get("mode"))
    return asyncio.run(go())

asyncio.run(walks())
for enabled in (False, True):
    kwh, calls, mode = pump_writes(enabled)
    print(f"pump with dhw_enabled={enabled}: planned hot water {kwh} kWh, action {mode}, writes {calls}")
print("RESULT violations", bad)
raise SystemExit(bool(bad))
