import sys,os,itertools,json; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from rig import _inline
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ids=itertools.count()
def mk(edits1, edits2=None, num_state=None):
    freeze(NOW)
    st={}
    if num_state is not None: st["number.curve"]=num_state
    hass=new_hass(st)
    entry=new_entry(hass, entry_id=f"hp{next(ids)}")
    r=save(hass,entry,"heat_curve",edits1,after_save=const.AFTER_SAVE_CLOSE)
    if edits2: r=save(hass,entry,"heat_curve",edits2,after_save=const.AFTER_SAVE_CLOSE)
    return hass,entry,r
def cycles(hass,entry,n,step_min=15, label=""):
    c=coordinator(hass,entry,NOW)
    seq=[]
    for i in range(n):
        t=NOW+timedelta(minutes=step_min*i); freeze(t)
        # alternate price shape so displace moves
        c._prices=[{"total":round(0.6+0.5*((h+i)%12)/12.0,4),"starts_at":(NOW+timedelta(hours=h-2)).isoformat(),"level":"NORMAL"} for h in range(60)]
        before=len(hass.services.calls)
        with mock.patch.object(cmod,"_await_optimize",_inline):
            d=asyncio.run(c._async_update_data())
        c.data=d
        w=[x[2].get("value") for x in hass.services.calls[before:] if x[0] in ("number","input_number")]
        if w:
            hass.states.set("number.curve",FakeState(str(w[-1]),attributes=hass.states.get("number.curve").attributes))
        seq.append((t.strftime("%H:%M"),round(d["schedule"][0].get("displace") or 0,1),w))
    print(label, [s for s in seq if s[2]], "nwrites", sum(len(s[2]) for s in seq), "displace0", [s[1] for s in seq][:12])
    return c
P=lambda: FakeState("40",attributes={"min":20,"max":60,"step":1})
K={const.CONF_HEAT_CURVE_DISPLACE_ENTITY:"number.curve",const.CONF_HEAT_CURVE_TARGET_KIND:"persistent"}
print("--- restart")
def cyc2(hass,entry,start,n,label):
    c=coordinator(hass,entry,start)
    out=[]
    for i in range(n):
        t=start+timedelta(minutes=15*i); freeze(t)
        c._prices=[{"total":round(0.6+0.5*(h%12)/12.0,4),"starts_at":(NOW+timedelta(hours=h-2)).isoformat(),"level":"NORMAL"} for h in range(72)]
        before=len(hass.services.calls)
        with mock.patch.object(cmod,"_await_optimize",_inline):
            d=asyncio.run(c._async_update_data())
        w=[x[2].get("value") for x in hass.services.calls[before:] if x[0] in ("number","input_number")]
        if w: hass.states.set("number.curve",FakeState(str(w[-1]),attributes={"min":20,"max":60,"step":1}))
        out.append((t.strftime("%H:%M"),w))
    print(label,[o for o in out if o[1]])
h,e,r=mk(K,{const.CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY:3,const.CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES:15},num_state=P())
cyc2(h,e,NOW,12,"before restart")
e2=FakeEntry(data=dict(e.data),options=dict(e.options),entry_id=e.entry_id)
h.config_entries.entries.append(e2)
cyc2(h,e2,NOW+timedelta(hours=3),12,"after restart")
