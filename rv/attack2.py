"""Second-round attacks: restart mid-quarter/mid-day, clock change, v12.0.0 files, second writer, collection after unload."""
import asyncio, gc, json, logging, os, random, subprocess, sys, weakref
from datetime import datetime, timedelta, timezone
sys.path[:0]=["tests/hastub","tests","custom_components"]; logging.disable(50)
from homeassistant.util import dt
from homeassistant.helpers import storage
from plants import _t2_coord
from harness import FakeState
from heatpump_optimizer import day_record as dr, ledger, running_signal as rs, room_history as rh
import heatpump_optimizer.coordinator as co
CFG=dict(heat_pump_power_entity="sensor.p",dhw_temp_entity="sensor.dhw",indoor_temp_entity="sensor.in",outdoor_temp_entity="sensor.out")
U=timezone.utc; M=lambda m:timedelta(minutes=m)
def make(t,wipe=True,minutes=30,**k):
    if wipe: storage._DISK.clear()
    dt.freeze(t); c=_t2_coord(**{**CFG,**k},optimization_interval=minutes); c._get_current_price=lambda:1.0
    co._price_reads=lambda _c:ledger.PriceReads(lambda ss:[1.0]*len(ss),lambda a,b:.45,lambda s,w:None)
    for e,v in (("sensor.in",21.3),("sensor.out",-4.),("sensor.dhw",48.)): c.hass.states.set(e,FakeState(str(v),unit="°C"))
    c._measured_power=1.9; c._current_state.room_temperature=21.; return c
def act(c,t,r): dt.freeze(t); c.adopt_action({"mode":"optimizing","power":2.,"dhw_power":0.,"space_reason":r,"dhw_reason":"idle"})
async def cyc(c,t,r): act(c,t,r); c._record_accuracy(); await dr.async_note_cycle(c,t)
Q=lambda t:int(t.timestamp())//900
def cell(rec,n,t):
    v=rec.ring.cells[n][Q(t)%dr.QUARTERS]
    return None if not rec.ring.has(Q(t)) or v==dr.NONE else v
why=lambda rec,t:(lambda v:None if v is None else rec.ring.codes[v])(cell(rec,"why_space",t))
async def restart(flush,reload):
    T=datetime(2026,12,1,10,12,tzinfo=U); c=make(T)
    for k in range(5): await cyc(c,T+M(30*k),"A")     # last close 12:12, quarter 12:00 open, A 12 min of it
    L=T+M(120)
    if reload:
        if flush: await dr.async_flush(c)
        c=make(L+M(1),False); t0=L+M(1)
    else: t0=L+M(1)
    (await cyc(c,t0,"B")) if reload else act(c,t0,"B")
    for k in range(1,4): await cyc(c,(t0 if reload else L)+M(30*k),"B")
    rec=dr.record_of(c); rows=[L-M(27)+M(15*i) for i in range(4)]
    print(f"{'reload' if reload else 'no reload':9s} flush={flush}: quarter 12:00 held A 12-13 min, B 2-3 min -> {why(rec,datetime(2026,12,1,12,tzinfo=U))}; rows 10:00..13:30",[cell(rec,'space',datetime(2026,12,1,10,tzinfo=U)+M(15*i)) for i in range(15)])
async def day(t0,label,minutes):
    c=make(t0,minutes=minutes); sig=rs.signal_for(c); dr.record_of(c); n=int(26*60/minutes); on=False; true=0.0
    await cyc(c,t0,"A"); e0=c._energy_totals["total_energy_kwh"]
    for h in list(sig.subscribers): h((dt.now(),False))
    sig.tracker.settled=False
    for k in range(1,n+1):
        t=t0+M(minutes*k)
        for a,b in ((minutes-9,True),(minutes-2,False)):
            dt.freeze(t-M(minutes)+M(a)); sig.tracker.settled=b
            for h in list(sig.subscribers): h((dt.now(),b))
        true+=420; await cyc(c,t,"A" if (k//4)%2 else "B")
    rec=dr.record_of(c); qs=range(Q(t0),Q(t0+M(minutes*n)))
    col=lambda x:[rec.ring.cells[x][q%dr.QUARTERS] if rec.ring.has(q) else None for q in qs]
    ok=lambda x:[v for v in x if v not in (None,dr.NONE)]
    print(f"{label:32s} {minutes:3d} min: quarters {len(qs)} with energy {len(ok(col('space')))}, each equal {len(set(ok(col('space'))))==1}, kWh {sum(ok(col('space'))+ok(col('dhw')))/1e4:.3f} of ledger {c._energy_totals['total_energy_kwh']-e0:.3f}, run s {sum(ok(col('on')))} of {true:.0f}")
    return [col(x) for x in dr.COLUMNS if x!="lap"]
async def collect():
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as K
    for mode in ("detached","record first made after detach"):
        T=datetime(2026,12,1,tzinfo=U); c=make(T); s=rs.signal_for(c)
        if mode=="detached": await cyc(c,T,"A"); rs.detach(s)
        else: dr._RECORDS.pop(c,None); rs.detach(s); act(c,T,"A")
        print("collect,",mode,": subscribers left",len(s.subscribers))
def old_files():
    r=random.Random(3); n=672; h=(lambda col:rh.History([29000010+30*i for i in range(n)],{f"sensor.{x}":{f:col(f) for f in rh.ROOM_FIELDS} for x in "ab"},{f:col(f) for f in rh.HOUSE_FIELDS}))(lambda f:[r.choice((None,r.randint(int(rh._RANGES[f][0]*rh.SCALE),int(rh._RANGES[f][1]*rh.SCALE)))) for _ in range(n)])
    src="import sys,json;sys.path[:0]=['tests/hastub','tests','custom_components']\nfrom heatpump_optimizer import room_history as r\nd=json.load(sys.stdin)\nprint(json.dumps([[r.stored(r.loaded(x)) for x in d]]))"
    docs=[rh.stored(h)]
    for f in (*rh.ROOM_FIELDS,*rh.HOUSE_FIELDS):
        lo,hi=rh._RANGES[f]
        for v in (lo*rh.SCALE,hi*rh.SCALE,lo*rh.SCALE-1,hi*rh.SCALE+1):
            d=json.loads(json.dumps(docs[0])); tgt=d["house"] if f in rh.HOUSE_FIELDS else d["rooms"]["sensor.a"]; x=tgt[f].split(","); x[5]=str(int(v)); tgt[f]=",".join(x); docs.append(d)
    out=json.loads(subprocess.run([sys.executable,"-c",src],cwd=sys.argv[1],input=json.dumps(docs),capture_output=True,text=True,check=True,env={k:v for k,v in os.environ.items() if k!="PYTHONPATH"}).stdout)[0]
    new=[rh.stored(rh.loaded(x)) for x in docs]
    print("v12.0.0 room_history files:",len(docs),"| read the same by base and prototype:",out==new,"| kept whole:",sum(x==y for x,y in zip(new,docs)),"| a column refused:",sum(x!=y for x,y in zip(new,docs)))
async def update():
    c=make(datetime(2026,12,1,tzinfo=U)); k=[x for x in storage._DISK if x.endswith("day_record")]
    await cyc(c,datetime(2026,12,1,tzinfo=U),"A"); r=dr.record_of(c)
    print("update: day_record file before",bool(k),"| loaded",r.loaded,"| rows",sum(v!=dr.NONE for v in r.ring.cells["lap"]))
    for name,bad in (("string","x"),("list",[1]),("columns null",{"last":1,"codes":[],"columns":None}),("huge last",{**dr.stored(dr.Ring()),"last":10**18}),("bool codes",{**dr.stored(dr.Ring()),"codes":[True]})):
        try: x=dr.loaded(bad); print("  file",name,"-> empty ring",all(v==dr.NONE for v in x.cells["lap"]))
        except Exception as e: print("  file",name,"RAISED",repr(e))
async def main():
    await restart(True,True); await restart(False,True); await restart(True,False)
    for m in (10,30,120):
        for d,l in ((datetime(2026,10,24,21,tzinfo=U),"autumn clock change"),(datetime(2027,3,27,22,tzinfo=U),"spring clock change"),(datetime(2026,12,1,22,tzinfo=U),"NULL ordinary day")): await day(d,l,m)
    await collect(); old_files(); await update()
print("zone",dt.DEFAULT_TIME_ZONE); asyncio.run(main())
