"""D16-s1-72, -75, -76, -77. Own metrics. Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D16-1/v_write.py
72: over every temperature the options flow offers (55..70, step 1) x entity steps x maxima: combinations whose write cannot be credited though an on-step value in [target, min(70,max)] exists, and how many of them raise the off-step notice.
75: on_entity_grid over random ranges: share below the minimum, split by whether the range holds a multiple of the step; HA's number.set_value refuses a value outside [min,max].
76: band overshoot over baselines and bands. 77: the day's count after a pre-call loss, by my own flip in off_restore.async_save_state."""
from vlib import *
from vlib import _n
import random
from dataclasses import replace
from heatpump_optimizer import legionella_notices as LN, issues
bad=told=tot=0; ex=[]; bystep={}
for step in(0.5,1,2,5):
    for mx in(60,65,70,75):
        for t in range(55,71):
            c=coord(plan([2.5]*4,[0]*4),dhw=(20,mx,step),extra={"dhw_legionella_enabled":True,"dhw_legionella_temp":float(t)})
            dt_util.freeze(T0); asyncio.run(c._update_current_state()); p=replace(c._thermal_model.params,dhw_legionella_enabled=True,dhw_legionella_temp=float(t))
            w=PA.cycle_write(c.hass,c.entry.data,p); tot+=1
            if w is None: continue
            reach=[k*step for k in range(1,400) if t<=k*step<=min(70,mx)]; m=LN.credit_margin_k(c.entry.data)
            if w.written_c<t-m and reach:
                bad+=1; bystep[step]=bystep.get(step,0)+1; n=LN.OffStepNotice(c.hass,c.entry.entry_id); raised=[]
                real=issues.create_issue
                with mock.patch.object(LN.issues if hasattr(LN,"issues") else issues,"create_issue",lambda *a,**k:raised.append(k.get("translation_key"))), mock.patch.object(issues,"set_issue",side_effect=lambda h,i,on,*a,**k:raised.append(i) if on else None):
                    n.check(p,c.entry.data)
                told+=n.signature is not None; ex.append((t,step,mx,w.written_c,bool(n.signature),raised[:1]))
out("72_uncredited_though_reachable",bad,f"of {tot} combinations; by step {bystep}"); out("72_of_them_with_notice",told,f"e.g. {ex[:2]} silent {[e for e in ex if not e[4]][:5]}")
c=coord(plan([2.5]*4,[0]*4),dhw=(20,65,5),extra={"dhw_legionella_enabled":True}); out("72_default_temperature",c._thermal_model.params.dhw_legionella_temp,"C (on a 5 C step: credited)")
rnd=random.Random(1); cnt={True:[0,0],False:[0,0]}
for _ in range(60000):
    step=rnd.choice((.1,.5,1,2,5)); lo=round(rnd.uniform(-10,60),1); hi=round(lo+rnd.uniform(.1,40),1); h=FakeHass({"number.x":FakeState("1",attributes={"min":lo,"max":hi,"step":step})})
    v=inputs.on_entity_grid(h,"number.x",rnd.uniform(lo-5,hi+5)); a,b=inputs.step_bounds(h,"number.x",lo,hi); k=a<=b+1e-9; cnt[k][0]+=1; cnt[k][1]+=v<lo-1e-9 or v>hi+1e-9
out("75_out_of_range_where_range_holds_a_step",cnt[True][1],f"of {cnt[True][0]}"); out("75_out_of_range_where_it_holds_none",cnt[False][1],f"of {cnt[False][0]}")
def night(lo,step,v,hi=23):
    from heatpump_optimizer import arbiter_record, pump_slots
    cap="binary_sensor.gchv_night_mode_frequency_reduction_active"; slot=next(iter(arbiter_record.NIGHT_KEYS)); cfg={"heat_pump_capacity_limited_entity":cap}; e=pump_slots.slot_entity(cfg,slot)
    c=coord(plan([2.5]*4,[0]*4),extra=cfg,ents={e:FakeState("10",attributes={"min":lo,"max":hi,"step":step})}); dt_util.freeze(T0); asyncio.run(PA._write(c,c.arbiter_inputs(),slot,v,T0))
    s=[d.get("value") for _,_,d in c.hass.services.calls if d.get("entity_id")==e]; return s[-1] if s else None
nb={(lo,st_):sum((x:=night(lo,st_,v)) is not None and not lo<=x<=23 for v in range(24)) for lo in(0,0.5,1) for st_ in(0.5,1)}
out("75_night_hours_0..23_sent_out_of_range_by_(min,step)",nb,"count of 24")
def ent(u,lo,hi,step,v): return {"number.c":FakeState(str(v),attributes={"min":lo,"max":hi,"step":step,"unit_of_measurement":u})}
def pers(base,band,disp,step=1.0,flip=False):
    h=FakeHass(ent("K",-9,9,step,base)); e=FakeEntry(data={"heat_curve_displace_entity":"number.c","heat_curve_target_kind":"persistent","heat_curve_persistent_band_k":band,"heat_curve_persistent_min_dwell_minutes":15.0,"heat_curve_persistent_writes_per_day":10},entry_id=f"p{next(_n)}")
    dt_util.freeze(T0); real=off_restore.async_save_state; cm=mock.patch.object(heat_curve.off_restore,"async_save_state",real)
    if flip:
        async def sv(*a,**k): r=await real(*a,**k); h.states.get("number.c").state="unavailable"; return r
        cm=mock.patch.object(heat_curve.off_restore,"async_save_state",sv)
    with cm: asyncio.run(heat_curve.write_persistent(h,e,heat_curve.EntryConfig.from_mapping(e.data),disp))
    s=[d["value"] for _,_,d in h.services.calls]; S=asyncio.run(off_restore.async_consumer_state(h,e,heat_curve.CONSUMER)); return (s[-1] if s else None),S.get("written"),S.get("count"),len(s)
worst=(0,)
over=n=0
for b10 in range(-9,10):
    for band in(1.0,1.5,2.0,3.0):
        for d in(-3,-2,-1,1,2,3):
            s,w,_,k=pers(b10/10,band,d)
            if s is None: continue
            n+=1; x=round(abs(s-b10/10)-band,3); over+=x>1e-6; worst=max(worst,(x,b10/10,band,d,s,w))
out("76_persistent_over_band",over,f"of {n}; worst (K,baseline,band,displace,sent,recorded) {worst}")
out("76_aligned_baseline_over_band",sum(abs(pers(0.0,b,d)[0]or 0)>b+1e-9 for b in(1.0,1.5,2.0,3.0) for d in(-3,-2,-1,1,2,3)),"count"); out("76_fine_step_0.1_over_band",sum(abs((pers(b/10,2.0,2,.1)[0] or 0)-b/10)>2+1e-6 for b in range(10)),"count")
for u in("K","°F"):
    r=[]
    for band in(1.0,2.0,3.0,4.0):
        h=FakeHass(ent(u,-9,9,1,0)); e=FakeEntry(data={"heat_curve_displace_entity":"number.c","heat_curve_offset_band_k":band,"optimization_interval":30},entry_id=f"o{next(_n)}"); asyncio.run(heat_curve.write_displace(h,e,heat_curve.EntryConfig.from_mapping(e.data),5))
        s=[d["value"] for _,_,d in h.services.calls][-1]; r.append(round(s/(1.8 if u!="K" else 1)-band,3))
    out(f"76_offset_{u}_overshoot_band1..4",r,"K")
out("77_flip_sent/recorded/count/calls",pers(0.0,2.0,2,flip=True),"");  out("77_null_no_flip",pers(0.0,2.0,2),"")
foot()
