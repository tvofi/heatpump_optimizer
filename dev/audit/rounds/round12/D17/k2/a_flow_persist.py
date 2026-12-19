"""D17 k2 slice A: every user / user_sensors / scenario_savings field, set through the
config flow as a user does, lands in the created entry, in the coordinator's EntryConfig,
and survives a restart (a second coordinator built from the same entry).

Metric: count of item fields whose submitted value is NOT the value the coordinator's
  EntryConfig carries after create_entry (keyed on EntryConfig.raw / attribute, the value
  the production seam delivers). Separately the same after reconfigure.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/a_flow_persist.py
        add --perturb to drop scenario_offset from the config-flow scenario submit path
        (mock of scenario_offer.validate_scenario_input's caller: flow._data pop), must move lost>0.
Expected: RESULT lost_fields=0, lost_after_restart=0, lost_after_reconfigure=0 (tolerance 0)
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox. Counts only.
Instrumented: heatpump_optimizer.config_flow:HeatPumpOptimizerConfigFlow (user, scenario_savings,
  user_sensors, finish_now, setup_overview, reconfigure), coordinator:HeatPumpOptimizerCoordinator.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, tempfile
from unittest import mock
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
TMP = tempfile.mkdtemp()
from harness import FakeHass, FakeEntry, FakeState  # noqa
from homeassistant.data_entry_flow import AbortFlow  # noqa
from heatpump_optimizer import config_flow, const, scenario_offer  # noqa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa

PERTURB = "--perturb" in sys.argv
c = const
USER = {"name": "My HP Entry", c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY, c.CONF_TIBBER_TOKEN: "",
        c.CONF_PRICE_ENTITY: "sensor.nordpool", c.CONF_WEATHER_ENTITY: "weather.home",
        c.CONF_SCENARIO_SAVINGS_ENABLED: True}
SCEN = {c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_TEMPLATE,
        c.CONF_SCENARIO_TEMPLATE: c.SCENARIO_TEMPLATE_SCALED, c.CONF_SCENARIO_FLAT_PRICE: 0.77,
        c.CONF_SCENARIO_SCALE: 1.3, c.CONF_SCENARIO_OFFSET: 0.11,
        c.CONF_SCENARIO_ENTITY: "sensor.alt_price", c.CONF_SCENARIO_CURRENCY_FACTOR: 1.0}
SENS = {
    "indoor": {c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"},
    "solar": {c.CONF_SOLAR_RADIATION_ENTITY: "sensor.rad", c.CONF_SOLAR_FORECAST_SOURCE: c.SOLAR_SOURCE_OPEN_METEO,
              c.CONF_SOLAR_LOCATION: {"latitude": 61.5, "longitude": 17.25}},
    "plant": {c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp", c.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.floor_ret",
              c.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower", c.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
              c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer", c.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode",
              c.CONF_HEAT_PUMP_DEFROST_ENTITY: "binary_sensor.defrost", c.CONF_HEAT_PUMP_ONLINE_ENTITY: "binary_sensor.online",
              c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.fault"},
}


async def step(flow, name, answers):
    try:
        return await getattr(flow, f"async_step_{name}")(dict(answers) if answers is not None else None)
    except AbortFlow as err:
        return {"type": "abort", "reason": err.reason}


def expected():
    e = {k: v for k, v in USER.items() if k != c.CONF_SCENARIO_SAVINGS_ENABLED}
    e.update(SCEN)
    for g in SENS.values():
        e.update(g)
    return e


def lost(cfg, exp):
    out = []
    for k, v in exp.items():
        got = cfg.raw.get(k) if hasattr(cfg, "raw") else cfg.get(k)
        if got != v:
            out.append((k, v, got))
    return out


async def main():
    hass = FakeHass()
    hass.states.set("sensor.nordpool", FakeState("1.0", unit="SEK/kWh"))
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    r = await step(flow, "user", None)
    r = await step(flow, "user", USER)
    hops = [r.get("step_id")]
    scen = dict(SCEN)
    if PERTURB:
        scen.pop(c.CONF_SCENARIO_OFFSET)  # the user's offset never reaches the entry
    r = await step(flow, "scenario_savings", scen)
    hops.append(r.get("step_id"))
    r = await step(flow, "user_sensors", SENS)
    hops.append(r.get("step_id"))
    r = await step(flow, "finish_now", None)
    hops.append(r.get("step_id"))
    r = await step(flow, "setup_overview", {})
    hops.append(r.get("type"))
    print("hops", hops, "title", r.get("title"))
    data, options = r.get("data", {}), r.get("options", {})
    entry = FakeEntry(data=data, options=options)
    exp = expected()
    co = HeatPumpOptimizerCoordinator(hass, entry)
    l1 = lost(co._ctx._config, exp)
    co2 = HeatPumpOptimizerCoordinator(FakeHass(), entry)
    l2 = lost(co2._ctx._config, exp)
    print("lost", l1, "after restart", l2)
    print("RESULT title_is_name=%d bool" % int(r.get("title") == USER["name"]))
    print("RESULT lost_fields=%d count" % len(l1))
    print("RESULT lost_after_restart=%d count" % len(l2))
    print("RESULT item_fields_checked=%d count" % len(exp))

    # Reconfigure: reopen with the same answers (flat sensors), nothing changed -> nothing lost.
    hass.config_entries._entries = getattr(hass.config_entries, "_entries", [])
    entry.domain = c.DOMAIN
    entry.unique_id = flow.unique_id
    try:
        hass.config_entries.async_entries = lambda domain=None: [entry]
    except Exception:
        pass
    rf = config_flow.HeatPumpOptimizerConfigFlow(); rf.hass = hass
    rf.context = {"source": "reconfigure", "entry_id": entry.entry_id}
    ru = {k: v for k, v in USER.items() if k != c.CONF_SCENARIO_SAVINGS_ENABLED}
    flat = {}
    for g in SENS.values():
        flat.update(g)
    captured = {}
    def upd(e, data=None, options=None, **kw):
        captured.update(data or {}); captured.update(options or {})
        captured["__title"] = kw.get("title")
    hass.config_entries.async_update_entry = upd
    async def reload(_id):
        return True
    hass.config_entries.async_reload = reload
    x = await step(rf, "reconfigure", ru)
    x = await step(rf, "user_sensors", flat)
    class _C: pass
    from heatpump_optimizer.entry_config import EntryConfig
    l3 = lost(EntryConfig.from_mapping({k: v for k, v in captured.items() if k != "__title"}), exp)
    print("reconfigure", x, "lost", l3)
    print("RESULT lost_after_reconfigure=%d count" % len(l3))
    # user.scenario_savings_enabled off: the scenario screen is skipped and no scenario key is stored.
    f2 = config_flow.HeatPumpOptimizerConfigFlow(); f2.hass = FakeHass()
    f2.hass.states.set("sensor.nordpool", FakeState("1.0", unit="SEK/kWh"))
    r = await step(f2, "user", {**USER, c.CONF_SCENARIO_SAVINGS_ENABLED: False})
    nxt = r.get("step_id")
    await step(f2, "user_sensors", {})
    await step(f2, "finish_now", None)
    r = await step(f2, "setup_overview", {})
    keys = set(r.get("data", {})) | set(r.get("options", {}))
    print("RESULT scenario_off_next_step_is_user_sensors=%d bool" % int(nxt == "user_sensors"))
    print("RESULT scenario_off_scenario_keys_stored=%d count" % len({k for k in keys if k.startswith("scenario_")}))


t0p, t0t = time.process_time(), time.thread_time()
asyncio.run(main())
tf = (time.process_time() - t0p) / max(1e-9, time.thread_time() - t0t)
print("RESULT thread_factor=%.3f" % tf)
print("RESULT load1=%.2f" % os.getloadavg()[0])
