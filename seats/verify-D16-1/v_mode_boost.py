"""D16-s1-02, -03, -73. Own metrics. Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D16-1/v_mode_boost.py
02: after a hot-water step, whether any hand-back path (plan past its end, stale, optimizer off = _release_row) leaves the select serving the house, by option set; and hours until a later heating step frees it.
03/73: written water set-point under a live boost minus the same step's set-point with no boost, and minus the full-power step's, by entity maximum and booked kW."""
from vlib import *
from heatpump_optimizer import boost as B
SETS={"split(Heating,DHW)":SPLIT,"tuya":TUYA,"modbus":MODBUS,"heating-only+combined":("Heating","Heating + DHW")}
for nm,opts in SETS.items():
    for path in("ended","stale","off"):
        c=coord(plan([0.0]*8,[2.0]*8),opts,mode=opts[0] if nm!="modbus" else "Heat + DHW",room=15.0)
        for m in(0,5,10): apply(c,T0+timedelta(minutes=m))
        before=st(c,"select.mode"); n=len(c.hass.services.calls)
        if path=="off":
            dt_util.freeze(T0+timedelta(minutes=15)); c._mode="off"; done=asyncio.run(PA._release_row(c.hass,c.entry,c.entry.data,"off")); deliver(c,n)
        else:
            if path=="stale": c._plan_is_stale=lambda *a,**k:True
            done=None
            for m in range(0,60,5): apply(c,T0+timedelta(minutes=(150 if path=="ended" else 15)+m))
        out(f"02_{nm}_{path}_house_served",int(serves(st(c,"select.mode"))[0]),f"bool (before {before!r}, after {st(c,'select.mode')!r}, release returned {done})")
c=coord(plan([0,0,0,2.5],[2.0,2.0,0,0]),SPLIT,mode="Heating",room=20.0)
for m in range(0,60,5):
    apply(c,T0+timedelta(minutes=m))
    if m in(25,40,45): out(f"02_split_fresh_plan_min{m}",st(c,"select.mode"),"option (min 30-45 idle, 45- heating)")
for mx in(55,65,70,71,75,100,None):
    for kw in(1.0,2.5,4.0):
        r=[]
        for b in(False,True):
            c=coord(plan([kw]*8,[0.0]*8),water=(20,mx,.5)); 
            if mx is None: del c.hass.states.get("number.water").attributes["max"]
            dt_util.freeze(T0)
            if b: asyncio.run(B.set_channel(c,B.CHANNEL_SPACE,True,refresh=False)); c._overlay_boost()
            apply(c,T0+timedelta(minutes=2)); r.append(float(st(c,"number.water")))
        out(f"03_max{mx}_booked{kw}kW_boost_minus_noboost",r[1]-r[0],f"K ({r[0]} -> {r[1]})")
foot()
