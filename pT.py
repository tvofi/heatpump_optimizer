"""Two entries in one Home Assistant, each with its own weather entity: whose notice stands, and when it ends."""
from rig2 import *
from homeassistant.helpers import issue_registry as ir
from heatpump_optimizer import issues
NOW_UP = {}
_c, _d = ir.async_create_issue, ir.async_delete_issue
def create(hass, domain, issue_id, **k): NOW_UP[issue_id] = (k.get("translation_key"), dict(k.get("translation_placeholders") or {})); return _c(hass, domain, issue_id, **k)
def delete(hass, domain, issue_id): NOW_UP.pop(issue_id, None); return _d(hass, domain, issue_id)
ir.async_create_issue, ir.async_delete_issue = create, delete
def up(): return {k: v for k, v in NOW_UP.items() if "weather" in k}
async def main():
    print("TREE", "head" if HEAD else "base")
    hass = LoopHass({}); ents = {"a": "weather.a", "b": "weather.b"}; dead = set()
    async def call(domain, service, data=None, blocking=False, return_response=False, **k):
        if service != "get_forecasts": return None
        e = data["entity_id"]; return {e: {"forecast": [] if e in dead else rows_of(dt_util.now(), -5.0)}}
    hass.services.async_call = call; cos = {}
    for n, e in ents.items():
        sensors(hass, NOW); hass.states.set(e, FakeState("cloudy", attributes={"temperature": -5.0, "temperature_unit": "°C"}, last_updated=NOW)); cos[n] = make(hass, FakeEntry(data=dict(BASE, weather_entity=e), entry_id=n), NOW)
    async def at(h, who="ab"):
        dt_util.freeze(NOW + timedelta(hours=h))
        for n in who: await cos[n]._fetch_weather_forecast()
        await settle(hass); print(f"{h:5.1f} h dead={sorted(dead)} up={up()}", flush=True)
    await at(0); dead.add("weather.a"); await at(1); dead.add("weather.b"); await at(3); await at(7.5); await at(9.5)
    dead.discard("weather.b"); await at(10); dead.add("weather.b"); await at(11); await at(17.5); dead.discard("weather.a"); await at(18)
    issues.release(hass, "b"); print("entry b unloaded", up())
    cos["b"] = make(hass, FakeEntry(data=dict(BASE, weather_entity="weather.b"), entry_id="b"), NOW + timedelta(hours=18)); await at(18.5); await at(24); await at(24.6)
asyncio.run(main())
