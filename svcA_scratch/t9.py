import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from homeassistant.helpers.storage import _reset_store_disk
async def call(hass, d):
    try: return await hass.services.async_call("heatpump_optimizer","assign_entity",d)
    except Exception as e: return repr(e)[:160]
async def main(key, ent):
    _reset_store_disk()
    hass, entry = make({}, states={"sensor.indoor2":"21.2","sensor.outdoor2":"-2","switch.x":"on","sensor.buf":"47"})
    await setup(hass, entry); await cycle(entry)
    c=entry.runtime_data
    c._apply_house_heat_loss_scale(1.3); c._house_heat_loss_samples=50
    await c._async_save_thermal_learning()
    r=await call(hass, {"key":key,"entity_id":ent})
    await integ.async_update_options(hass, entry)
    await reload(hass, entry); await cycle(entry); c=entry.runtime_data
    print(key, ent, r, "-> config", entry.options.get(key), "scale", c._house_heat_loss_scale, "samples", c._house_heat_loss_samples)
async def misc():
    _reset_store_disk()
    hass, entry = make({}, states={"switch.x":"on","sensor.buf":"47"})
    await setup(hass, entry); d=await cycle(entry); print(" before buffer", d.get("buffer_tank_temperature"))
    print("missing", await call(hass, {"key":"buffer_tank_temp_entity","entity_id":"sensor.nope"}))
    print("wrongdomain", await call(hass, {"key":"buffer_tank_temp_entity","entity_id":"switch.x"}))
    print("ok", await call(hass, {"key":"buffer_tank_temp_entity","entity_id":"sensor.buf"}), entry.options.get("buffer_tank_temp_entity"))
    await reload(hass, entry); d=await cycle(entry); print(" buffer temp payload", d.get("buffer_tank_temperature"))
    print("clear", await call(hass, {"key":"buffer_tank_temp_entity","entity_id":""}), entry.options.get("buffer_tank_temp_entity"))
    await reload(hass, entry); d=await cycle(entry); print(" buffer temp payload", d.get("buffer_tank_temperature"))
    print("setpoint", await call(hass, {"key":"mixing_valve_target_entity","entity_id":"","manual_setpoint":19.5}), entry.options.get("mixing_valve_target"))
    print("setpoint other slot", await call(hass, {"key":"buffer_tank_temp_entity","entity_id":"","manual_setpoint":25}), entry.options.get("mixing_valve_target"))
asyncio.run(misc())
