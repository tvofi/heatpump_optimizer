# Lens-2 harness for D17-k2-3. Run from WT: PYTHONPATH=tests/hastub python3 OUT/D17-k2-3.py
# Promise (strings.json config.step.device_prefill.data_description): dhw_windows,
# dhw_legionella_interval_days, silent_mode_windows, space_setpoint_unit,
# mixing_valve_write_target_kind are "read from the pump's ... registers".
# Own metric: a device in the registry whose entities ARE the pump's register sensors
# (the GCHV package's own entity ids and descriptive names, platform "modbus",
# with valid register values), picked on the setup Pre-fill page; count how many
# of those five fields the preview form presents. Positive control: the same
# states read through modbus_prefill.candidates (the options page route) and infer.
import os, sys, asyncio, pathlib, tempfile
os.environ.setdefault("OMP_NUM_THREADS", "1")
ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT / "tests")); sys.path.insert(0, str(ROOT / "custom_components"))
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="g4k23_"))
import voluptuous as vol
from harness import FakeHass, FakeState
from homeassistant.data_entry_flow import AbortFlow
from heatpump_optimizer import config_flow, const, modbus_prefill

FIELDS = ["dhw_windows", "dhw_legionella_interval_days", "silent_mode_windows",
          "space_setpoint_unit", "mixing_valve_write_target_kind"]
P = "pump"
REGS = {  # addr: (raw value, descriptive name)
    404: (500, "DHW setpoint"), 405: (650, "Anti legionella temperature"),
    406: (400, "DHW minimum temperature"), 518: (22 * 256, "Night mode start"),
    519: (6 * 256, "Night mode end"), 711: (0b11111110, "DHW schedule days"),
    712: (6 * 256, "DHW schedule start"), 713: (8 * 256 + 30, "DHW schedule stop"),
    714: (0b10100000, "Anti legionella days"), 4109: (0, "Control mode"), 601: (7, "Backup heater type"),
}

def build():
    from homeassistant.helpers import device_registry as dr, entity_registry as er
    hass = FakeHass()
    dr.async_get(hass).add("dev_modbus", name="Pump")
    reg = er.async_get(hass)
    for a, (raw, name) in REGS.items():
        eid = f"sensor.{P}_gchv_r{a}"
        reg.add(eid, unique_id=eid, device_id="dev_modbus", platform="modbus",
                original_name=name, original_device_class=None, unit_of_measurement=None)
        hass.states.set(eid, FakeState(str(raw)))
    return hass

def keys(result):
    s = result.get("data_schema") or vol.Schema({})
    return {str(getattr(m, "schema", m)) for m in s.schema}

async def drive(two_zone):
    hass = build()
    f = config_flow.HeatPumpOptimizerConfigFlow(); f.hass = hass
    async def st(n, a=None):
        try: return await getattr(f, f"async_step_{n}")(a)
        except AbortFlow as e: return {"type": "abort", "reason": e.reason}
    await st("user", {"name": "HPO", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
                      const.CONF_PRICE_ENTITY: "sensor.price", const.CONF_WEATHER_ENTITY: "weather.home"})
    await st("user_sensors", {})
    qs = await st("quick_setup", None)
    ans = {}
    for m in qs["data_schema"].schema:
        d = getattr(m, "default", vol.UNDEFINED)
        if d is not vol.UNDEFINED: ans[str(m.schema)] = d() if callable(d) else d
    ans["two_zone"] = two_zone
    await st("quick_setup", ans)
    await st("device_prefill", None)
    r = await st("device_prefill", {"prefill_device": "dev_modbus"})
    return r, keys(r)

shown = set(); step_ids = []
for tz in (False, True):
    r, k = asyncio.run(drive(tz)); shown |= k; step_ids.append((r.get("type"), r.get("step_id"), sorted(r.get("errors") or {})))
print("# preview results:", step_ids)
print("# shown keys:", sorted(shown))
print(f"RESULT setup_register_fields_presented={sum(f in shown for f in FIELDS)} of_{len(FIELDS)}")
# positive control: options page route on the same states
hass = build()
snap = modbus_prefill.snapshot(hass.states.get, modbus_prefill.candidates(P))
inf = modbus_prefill.infer(snap, {**config_flow._ABSENT_FALLBACKS})
print("# prefix infer:", {k: inf.get(k) for k in FIELDS})
print(f"RESULT prefix_route_fields_inferred={sum(inf.get(f) is not None for f in FIELDS)} of_{len(FIELDS)} (mixing valve needs two-zone)")
