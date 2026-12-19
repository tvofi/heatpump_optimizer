import sys,os,itertools,json; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from rig import _inline
from types import SimpleNamespace as NS
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ids=itertools.count()
def mk(pres):
    freeze(NOW)
    hass=new_hass({"person.me":FakeState(pres),"calendar.hol":FakeState("off")})
    entry=new_entry(hass,entry_id=f"tg{next(ids)}")
    save(hass,entry,"away",{const.CONF_AWAY_PRESENCE_ENTITY:"person.me",const.CONF_HOLIDAY_CALENDAR_ENTITY:"calendar.hol"},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    return hass,entry,c
for pres in ("home","not_home"):
    for tog in (True,False):
        hass,entry,c=mk(pres)
        asyncio.run(c.async_set_away(tog,refresh=False))
        r,d=solve(c)
        print("person",pres,"toggle",tog,"away",d["away_active"],d.get("away_source"),d.get("away_override_active"))
# listener: does a state change request a refresh?
hass,entry,c=mk("home")
L=getattr(hass,"state_listeners",[])
print("listeners", [l[0] for l in L])
reqs=[]
async def fake_refresh(): reqs.append(1)
c.async_request_refresh=fake_refresh
tasks=[]
entry.async_create_background_task=lambda h,coro,name=None: (tasks.append(name), asyncio.run(coro) if False else coro.close())
for ids_,act in L:
    if "person.me" in ids_:
        act(NS(data={"old_state":FakeState("home"),"new_state":FakeState("not_home")}))
    if "calendar.hol" in ids_:
        act(NS(data={"old_state":FakeState("off"),"new_state":FakeState("on",attributes={"start_time":"2026-01-15 00:00:00","end_time":"2026-01-16 00:00:00"})}))
print("refresh tasks", tasks)
