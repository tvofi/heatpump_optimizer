import sys,os,itertools,json,time; sys.path.insert(0,'dev/audit/rounds/r12pre/D17-k1/C')
from rig import *
from types import SimpleNamespace as NS
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
subs=[]
async def sub(hass, topic, cb, qos=0, **k):
    subs.append((topic,cb,qos)); return lambda: None
with mock.patch.object(cmod.mqtt,"async_subscribe",sub):
    for topic in ("ecl/state",""):
        subs.clear()
        freeze(NOW); hass=new_hass({}); entry=new_entry(hass,entry_id=f"stt{topic.replace('/','')}")
        save(hass,entry,"heat_curve",{const.CONF_ECL110_STATE_TOPIC:topic,const.CONF_ECL110_DISPLACE_SET_TOPIC:"ecl/set"},after_save=const.AFTER_SAVE_CLOSE)
        c=coordinator(hass,entry,NOW)
        asyncio.run(asyncio.sleep(0)) 
        # run spawned tasks
        for t in list(getattr(c,'_tasks',[]) or []): pass
        asyncio.run(c._async_setup_ecl110_state_subscription()) if not subs else None
        print("topic",repr(topic),"subs",[(s[0],s[2]) for s in subs])
        if subs:
            subs[0][1](NS(payload=json.dumps({"displace":4,"effective_displace":3.5})))
            print(" published", c.data.get("ecl110_effective_displace") if isinstance(c.data,dict) else None, c._ecl110_current_displace)
