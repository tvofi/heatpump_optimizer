"""The reviewer's rv/attack.py, with a full two weeks and more places of fault added. PYTHONPATH=tests/hastub:tests:custom_components python spike/review_points.py"""
import asyncio, sys, math, json, logging
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
sys.path[:0]=["tests/hastub","tests","custom_components"]
logging.disable(50)
from homeassistant.util import dt
from homeassistant.helpers import storage
import plants
from plants import _t2_coord
from harness import FakeState
from heatpump_optimizer import day_record as dr, ledger, debugger, running_signal
import heatpump_optimizer.coordinator as co
T0=datetime(2026,12,1,tzinfo=timezone.utc)
CFG=dict(heat_pump_power_entity="sensor.p",dhw_temp_entity="sensor.dhw",indoor_temp_entity="sensor.in",outdoor_temp_entity="sensor.out")
filled=lambda rec,n:sum(v!=dr.NONE for v in rec.ring.cells[n])
def make(minutes,priced=lambda t:True):
    storage._DISK.clear(); dt.freeze(T0); c=_t2_coord(**CFG,optimization_interval=minutes)
    c._get_current_price=lambda:1.0 if priced(dt.now()) else None
    co._price_reads=lambda _c:ledger.PriceReads(lambda ss:[1.0 if priced(s) else None for s in ss],lambda a,b:.45,lambda s,w:None)
    for e,v in (("sensor.in",21.3),("sensor.out",-4.),("sensor.dhw",48.)): c.hass.states.set(e,FakeState(str(v),unit="°C"))
    c._measured_power=1.9; c._current_state.room_temperature=21.; return c,dr.record_of(c)
async def cyc(c,t,reason="cheap_price"):
    dt.freeze(t); c.adopt_action({"mode":"optimizing","power":2.,"dhw_power":0.,"space_reason":reason,"dhw_reason":"idle"}); c._record_accuracy(); await dr.async_note_cycle(c,t)
async def clock(shift,priced,label,wrong=2):
    c,rec=make(30,priced); t=T0
    for k in range(97): await cyc(c,T0+timedelta(minutes=30*k))
    t=T0+timedelta(minutes=30*96); a=filled(rec,"space")
    for k in range(1,wrong+1): await cyc(c,t+shift+timedelta(minutes=30*k))
    b=filled(rec,"space")
    for k in range(wrong+1,wrong+4): await cyc(c,t+timedelta(minutes=30*k))
    print(f"{label:58s} rows before {a}, after {wrong} cycles on the wrong clock {b}, three right cycles later {filled(rec,'space')}")
async def full(shift,label,wrong):
    c,rec=make(30); t=T0
    for k in range(673): await cyc(c,T0+timedelta(minutes=30*k))
    t=T0+timedelta(days=14); q1=int(t.timestamp())//900-1
    truth={q:rec.ring.cells["space"][q%dr.QUARTERS] for q in range(q1-dr.QUARTERS+1,q1+1) if rec.ring.has(q)}
    for k in range(1,wrong+1): await cyc(c,t+shift+timedelta(minutes=30*k))
    kept=sum(rec.ring.has(q) and rec.ring.cells["space"][q%dr.QUARTERS]==v for q,v in truth.items())
    for k in range(wrong+1,wrong+4): await cyc(c,t+timedelta(minutes=30*k))
    now=int((t+timedelta(minutes=30*(wrong+3))).timestamp())//900
    print(f"full ring, {label:16s} {wrong:3d} wrong cycles: {len(truth)} rows, kept {kept}, in the two weeks to now after three right cycles {sum(rec.ring.has(q) for q in range(now-dr.QUARTERS,now))}")
async def main():
    print("== full two weeks")
    for s,l in ((timedelta(days=400),"400 days ahead"),(timedelta(days=-400),"400 days behind"),(timedelta(hours=-6),"6 h behind"),(timedelta(hours=1),"1 h ahead"),(timedelta(0),"NULL right")):
        for w in (1,2,10): await full(s,l,w)
    print("== the clock is wrong for two or more cycles")
    yes=lambda t:True; spot=lambda t:abs((t-T0).days)<4
    for s,l in ((timedelta(days=400),"400 days ahead"),(timedelta(days=-400),"400 days behind"),(timedelta(hours=-6),"6 h behind")):
        await clock(s,yes,l+", price always known (fixed price)"); await clock(s,spot,l+", no price there (spot)")
    await clock(timedelta(0),yes,"NULL right clock"); await clock(timedelta(days=400),yes,"NULL one wrong cycle",1)
    print("== share of quarters with a value, two days, room/outdoor/tank against space")
    for m in (10,15,30,60,120):
        c,rec=make(m)
        for k in range(int(2880/m)+1): await cyc(c,T0+timedelta(minutes=m*k))
        print(f"interval {m:3d} min:",{n:f"{filled(rec,n)}/192" for n in ("space","room","outdoor","tank")})
    print("== the action that held a quarter longest, cut by a cycle")
    for cuts in ((),(4,),(3,6)):
        rec=dr.DayRecord(None); A={"mode":"optimizing","space_reason":"A","dhw_reason":"i"}; B=A|{"space_reason":"B"}
        at=lambda m:T0+timedelta(minutes=m)
        rec.note_action(A,at(0)); [rec.note_action(None,at(m)) for m in cuts]; rec.note_action(B,at(9)); rec.note_action(None,at(15))
        rec._take_waiting(int(T0.timestamp())//900); q=int(T0.timestamp())//900
        print(f"A held 9 min, B 6 min, cycles at {cuts}: recorded",rec.ring.codes[rec.ring.cells['why_space'][q%dr.QUARTERS]])
    print("== one fault inside the record")
    for where in (None,"note_settled","note_action","note_run","take","_settle"):
        c,rec=make(30); await cyc(c,T0); before=dict(c._energy_totals); old=getattr(dr.DayRecord,where) if where else None
        def boom(*a,**k): raise RuntimeError("fault in the record")
        if where: setattr(dr.DayRecord,where,boom)
        t=T0+timedelta(minutes=30); dt.freeze(t); said=""
        try: c.adopt_action({"mode":"optimizing","power":2.,"dhw_power":0.,"space_reason":"x","dhw_reason":"idle"})
        except RuntimeError as e: said+="adopt_action raised; "
        try: c._record_accuracy()
        except RuntimeError as e: said+="_record_accuracy raised"
        heard=[]; sig=running_signal.signal_for(c); running_signal.subscribe(sig,heard.append)
        try:
            for hear in list(sig.subscribers): hear((t,True))
        except RuntimeError as e: said+="a later subscriber was not told; "
        try: await dr.async_note_cycle(c,t)
        except RuntimeError as e: said+="cycle step raised, inside its fence; "
        try: await dr.async_flush(c)
        except RuntimeError as e: said+="unload raised; "
        if where: setattr(dr.DayRecord,where,old)
        print(f"fault in {where}:",{k:round(c._energy_totals[k]-before.get(k,0),3) for k in ("total_energy_kwh","total_cost") if k in c._energy_totals},"|",said or "nothing raised", "| start counter told",len(heard)==1,"| action adopted",c._current_action["space_reason"]=="x" if hasattr(c,"_current_action") else None,"| next prediction opened",c._pending_prediction["when"]==t)
    print("== one fault, then whole cycles: kWh booked over 3 h of 1.9 kW (5.7 is right)")
    for bad in (False,True):
        c,rec=make(30); await cyc(c,T0); b=c._energy_totals["total_energy_kwh"]; old=dr.DayRecord.note_settled
        for k in range(1,7):
            if bad and k==2: dr.DayRecord.note_settled=boom
            try: await cyc(c,T0+timedelta(minutes=30*k))
            except RuntimeError: pass
            dr.DayRecord.note_settled=old
        print("fault in the second of six cycles" if bad else "NULL no fault",round(c._energy_totals["total_energy_kwh"]-b,3))
    print("== debug bundle"); ks=debugger.store_keys("e"); print("store_keys names the day record:","day_record" in ks,"| and room_history:","room_history" in ks)
    c,rec=make(30)
    for k in range(20): await cyc(c,T0+timedelta(minutes=30*k))
    await dr.async_flush(c); print("the store document on disk carries columns:",[k for k in storage._DISK if k.endswith("day_record")][:1]!=[])
    dt.freeze(None)
asyncio.run(main())
