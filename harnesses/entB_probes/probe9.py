import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from datetime import datetime, timezone
from heatpump_optimizer import boost
T0=dt_util.now().replace(minute=5, second=0, microsecond=0); dt_util.freeze(T0)
EX={"heat_pump_switch_entity":"switch.hp"}
ST={"sensor.indoor":"22.8","sensor.outdoor":"8.0","switch.hp":"on"}
def act(c): a=c.data["current_action"]; return (a["power"], a["dhw_power"], a.get("heat_pump_on"), c.mode)
hass, entry, coord = make(EX, ST, entry_id="p9")
sws = switches(hass, entry, coord)
run(cycle(coord)); print("base", act(coord))
async def go(e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(hass)
for n in ("boost_space","dhw_boost","block_space","block_dhw"): pass
run(go(sws["boost_space"],True)); run(go(sws["dhw_boost"],True)); run(go(sws["external_heat_ignore_block"],True))
run(cycle(coord)); print("boosts on", act(coord), sws["boost_space"].is_on, sws["dhw_boost"].is_on)
print("learning frozen?", coord.data.get("learners_frozen"), coord.data.get("learner_freeze_reason"))
# restart at +30 min
dt_util.freeze(T0+timedelta(minutes=30))
hass2, entry2, coord2 = make(EX, ST, entry_id="p9"); sws2=switches(hass2, entry2, coord2)
run(cycle(coord2)); print("restart", act(coord2), {k:sws2[k].is_on for k in sws2}, sws2["boost_space"].extra_state_attributes)
dt_util.freeze(T0+timedelta(minutes=125)); run(cycle(coord2)); print("+125min", act(coord2), sws2["boost_space"].is_on, sws2["dhw_boost"].is_on, coord2.data.get("learners_frozen"), coord2.data.get("learner_freeze_reason"))
dt_util.freeze(T0+timedelta(hours=2+11.5)); run(cycle(coord2)); print("+13.5h", coord2.data.get("learners_frozen"), coord2.data.get("learner_freeze_reason"))
dt_util.freeze(T0+timedelta(hours=2+12.5)); run(cycle(coord2)); print("+14.5h", coord2.data.get("learners_frozen"), coord2.data.get("learner_freeze_reason"))
# blocks across restart
dt_util.freeze(T0+timedelta(hours=20))
hass3, entry3, coord3 = make(EX, {**ST,"sensor.indoor":"21.5","sensor.outdoor":"3.0"}, entry_id="p9b"); sws3=switches(hass3, entry3, coord3); run(cycle(coord3)); print("b base", act(coord3))
async def go3(e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(hass3)
run(go3(sws3["block_space"],True)); run(go3(sws3["block_dhw"],True)); run(cycle(coord3)); print("blocks", act(coord3), hass3.states.get("switch.hp").state)
dt_util.freeze(T0+timedelta(hours=20.5))
hass4, entry4, coord4 = make(EX, {**ST,"sensor.indoor":"21.5","sensor.outdoor":"3.0"}, entry_id="p9b"); sws4=switches(hass4, entry4, coord4); run(cycle(coord4)); print("blocks restart", act(coord4), sws4["block_space"].is_on, sws4["block_dhw"].is_on, hass4.services.calls)
dt_util.freeze(T0+timedelta(hours=22.1)); run(cycle(coord4)); print("blocks expired", act(coord4), sws4["block_space"].is_on)
