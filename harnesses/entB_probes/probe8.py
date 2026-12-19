import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OPTS=["Heating","DHW (Hot Water)","Heating + DHW","Cooling","Off"]
EX={"heat_pump_switch_entity":"switch.hp","heat_pump_mode_entity":"select.hp_mode","pump_duty_mode":"control"}
ind=sys.argv[1]; out=sys.argv[2]; tank=sys.argv[3]
ST={"sensor.indoor":ind,"sensor.outdoor":out,"switch.hp":"on","select.hp_mode":FakeState("Heating + DHW",attributes={"options":OPTS}),
    "sensor.tank":FakeState(tank, attributes={"unit_of_measurement": "°C", "device_class":"temperature"})}
PR=(lambda h: 0.2 if h in (2,3) else 1.5) if os.environ.get("CHEAPNOW") else None
hass, entry, coord = make(EX, ST, entry_id="p8", price=PR)
sws = switches(hass, entry, coord)
def act(): a=coord.data["current_action"]; return (a["power"], a["dhw_power"], a.get("mode"), a.get("heat_pump_on"))
d = run(cycle(coord)); print("base", act(), hass.services.calls)
async def go(e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(hass)
for names in (["boost_space"],["dhw_boost"],["block_space"],["block_dhw"],["block_space","block_dhw"],["boost_space","dhw_boost"]):
    hass.services.calls.clear()
    for n in names: run(go(sws[n],True))
    print(names,"on", act(), [sws[n].extra_state_attributes for n in names], hass.services.calls)
    hass.services.calls.clear()
    run(cycle(coord)); print("  cycle", act(), hass.services.calls)
    hass.services.calls.clear()
    for n in names: run(go(sws[n],False))
    run(cycle(coord)); print("  off", act(), hass.services.calls)
