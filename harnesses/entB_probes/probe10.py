import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
EX=eval(sys.argv[1])
ST={"sensor.indoor":"22.8","sensor.outdoor":"8.0","switch.hp":"on"}
hass, entry, coord = make(EX, ST, entry_id="p10")
sws = switches(hass, entry, coord)
run(cycle(coord))
for n in ("dhw_boost","block_dhw"):
    e=sws[n]; print(n, "available", e.available, "regdefault", getattr(e,"entity_registry_enabled_default",None))
async def go(e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(hass)
run(go(sws["dhw_boost"],True)); run(cycle(coord)); a=coord.data["current_action"]; print("dhw boost on nodhw", a["power"], a.get("dhw_power"), a["heat_pump_on"], sws["dhw_boost"].is_on, hass.states.get("switch.hp").state)
print("dhw_enabled", coord.thermal_params.dhw_enabled, coord.data.get("dhw_enabled"), {k:v for k,v in coord.entry.data.items() if "dhw" in k})
