from rig2 import *
from homeassistant.exceptions import HomeAssistantError
T = -15.0
async def reload_case(thermometer):
    cfg = dict(BASE, **({"outdoor_temp_entity": "sensor.outdoor"} if thermometer is not None else {}))
    hass, entry = LoopHass({}), FakeEntry(data=cfg)
    weather(hass, NOW, T, {"weather.home": {"forecast": rows_of(NOW, T)}}); sensors(hass, NOW, thermometer)
    one = make(hass, entry, NOW)
    one.data = await one._async_update_data(); await settle(hass)
    report(one, f"before the reload, 1st cycle (thermometer {thermometer})")
    later = NOW + timedelta(minutes=15); dt_util.freeze(later)
    weather(hass, later, T, {"weather.home": {"forecast": rows_of(later, T)}}); sensors(hass, later, thermometer)
    one.data = await one._async_update_data(); await settle(hass)
    report(one, "before the reload, 2nd cycle")
    handed = one.data
    now = NOW + timedelta(minutes=20); dt_util.freeze(now)
    weather(hass, now, T, {"weather.home": {"forecast": rows_of(now, T)}}); sensors(hass, now, thermometer)
    two = make(hass, entry, now, skip_first_solve=True, reload_handover=handed)
    two.data = await two._async_update_data(); await settle(hass)
    report(two, "after the reload, republished")
    two.data = await two._async_update_data(); await settle(hass)
    report(two, "after the reload, FIRST SOLVE")
    now += timedelta(minutes=15); dt_util.freeze(now)
    weather(hass, now, T, {"weather.home": {"forecast": rows_of(now, T)}}); sensors(hass, now, thermometer)
    two.data = await two._async_update_data(); await settle(hass)
    report(two, "after the reload, second solve")

async def restart_dead():
    cfg = dict(BASE); hass, entry = LoopHass({}), FakeEntry(data=cfg)
    weather(hass, NOW, T, HomeAssistantError("weather.home is unavailable"), available=False); sensors(hass, NOW)
    co = make(hass, entry, NOW, skip_first_solve=True)
    co.data = await co._async_update_data(); await settle(hass)
    report(co, "restart, weather silent: light refresh")
    now = NOW
    for n in range(3):
        co.data = await co._async_update_data(); await settle(hass)
        report(co, f"restart, weather silent: solve at +{(now-NOW).total_seconds()/3600:.1f} h")
        now += timedelta(hours=1); dt_util.freeze(now); sensors(hass, now); set_prices(co, prices(now))
        weather(hass, now, T, HomeAssistantError("weather.home is unavailable"), available=False)

async def main():
    print("TREE", "head" if HEAD else "base", ROOT)
    await reload_case(None); await reload_case(T); await restart_dead()
asyncio.run(main())
