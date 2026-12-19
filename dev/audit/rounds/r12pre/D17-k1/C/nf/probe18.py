import sys,os,itertools,json,time; sys.path.insert(0,'dev/audit/rounds/r12pre/D17-k1/C')
from rig import *
from rig import _inline
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ATTR={"min":20,"max":60,"step":1}
def cyc(hass,c,start,n,shift=0,label=""):
    out=[]
    for i in range(n):
        t=start+timedelta(minutes=15*i); freeze(t)
        c._prices=[{"total":round(0.6+0.5*((h+shift)%12)/12.0,4),"starts_at":(NOW+timedelta(hours=h-2)).isoformat(),"level":"NORMAL"} for h in range(80)]
        b=len(hass.services.calls)
        with mock.patch.object(cmod,"_await_optimize",_inline):
            d=asyncio.run(c._async_update_data())
        c.data=d
        w=[x[2].get("value") for x in hass.services.calls[b:] if x[0] in ("number","input_number")]
        if w: hass.states.set("number.curve",FakeState(str(w[-1]),attributes=ATTR))
        out.append((t.strftime("%H:%M"),round(d["schedule"][0].get("displace") or 0,1),w))
    print(label,[o for o in out if o[2]])
def off(hass,c,label):
    b=len(hass.services.calls)
    asyncio.run(c.async_set_mode(const.MODE_OFF))
    w=[x[2].get("value") for x in hass.services.calls[b:] if x[0] in ("number","input_number")]
    if w: hass.states.set("number.curve",FakeState(str(w[-1]),attributes=ATTR))
    print(label,"off writes",w, "entity now", hass.states.get("number.curve").state)
for kind in ("persistent","offset"):
    freeze(NOW)
    hass=new_hass({"number.curve":FakeState("40" if kind=="persistent" else "0",attributes=ATTR if kind=="persistent" else {"min":-5,"max":5,"step":1})})
    if kind=="offset": ATTR={"min":-5,"max":5,"step":1}
    entry=new_entry(hass,entry_id=f"rs{kind}")
    save(hass,entry,"heat_curve",{const.CONF_HEAT_CURVE_DISPLACE_ENTITY:"number.curve",const.CONF_HEAT_CURVE_TARGET_KIND:kind},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    cyc(hass,c,NOW,2,label=kind+" before restart")
    e2=FakeEntry(data=dict(entry.data),options=dict(entry.options),entry_id=entry.entry_id); hass.config_entries.entries.append(e2)
    c2=coordinator(hass,e2,NOW+timedelta(hours=2))
    cyc(hass,c2,NOW+timedelta(hours=2),8,label=kind+" after restart")
    off(hass,c2,kind)
