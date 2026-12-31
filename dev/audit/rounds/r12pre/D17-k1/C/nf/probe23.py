import sys,os,itertools,json,time; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from rig import _inline
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
freeze(NOW); hass=new_hass({}); entry=new_entry(hass,entry_id="mqoff")
save(hass,entry,"heat_curve",{const.CONF_ECL110_DISPLACE_SET_TOPIC:"ecl/set",const.CONF_ECL110_COMMAND_TOPIC:"ecl/cmd",const.CONF_ECL110_RETAIN:True},after_save=const.AFTER_SAVE_CLOSE)
c=coordinator(hass,entry,NOW)
with mock.patch.object(cmod,"_await_optimize",_inline):
    d=asyncio.run(c._async_update_data())
c.data=d
b=len(hass.services.calls)
asyncio.run(c.async_set_mode(const.MODE_OFF))
print("off:", [(x[2]["topic"],x[2]["payload"][:60],x[2]["retain"]) for x in hass.services.calls[b:] if x[0]=="mqtt"])
b=len(hass.services.calls)
freeze(NOW+timedelta(minutes=15))
with mock.patch.object(cmod,"_await_optimize",_inline):
    d=asyncio.run(c._async_update_data())
print("cycle while off:", [(x[2]["topic"],x[2]["payload"][:60]) for x in hass.services.calls[b:] if x[0]=="mqtt"])
