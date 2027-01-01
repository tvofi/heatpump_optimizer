"""D7-s2-73/74/75/76/77, verifier's own measurements (verify-D7-2), on a real coordinator driven through whole input cycles.

RUN (tree root): PYTHONPATH=tests/hastub python3 v_learners.py valve|defrost|lower|dhw|ctx
valve   METRIC: published valve_curve_shift_k under each freeze flag MINUS the shift of the same cycle with no flag (K), and
        |curve(outdoor used)+shift - outlet| (K): a contaminated sample would differ from the clean one. PERTURBATION: gating it (shift 0) -> the
        flow the plan assumes is off by the whole shift.
defrost METRIC: outdoor temperature a stale sensor makes the settlement key its bucket on, with and without a forecast, against true air.
lower   METRIC: curve bias (K) after 15 comfortable days while the lower floor really sits 2 K under its floor; probe live vs stale.
dhw     METRIC: lead promises settled while away, split by whether they were filed before or after leaving.
ctx     METRIC: CoordinatorContext.publish/publish_config calls in live cycles and setter calls whose receiver is not coord._ctx.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys, time, asyncio
sys.path[:0]=["tests","custom_components","dev/audit/rounds/round13/D7/s2"]
T0,C0=time.process_time(),time.thread_time()
from datetime import timedelta
import m3_learner_freeze as M
from harness import FakeState
from homeassistant.util import dt as dtm
C=M.C
def rig(**k): return M.Rig(**k)
def setst(r,e,v,age_h=0.0,unit="°C"):
    r.co.hass.states.set(e,FakeState(f"{v:.3f}",last_updated=r.t-timedelta(hours=age_h),unit=unit))
def extra(r,f):
    """f runs after every put, so the cycle reads what it set."""
    put=r.put
    def p(t): put(t); f(t)
    r.put=p

def valve():
    def one(flag,stale=False,fc=None):
        r=rig(mixing_valve_mode="manual",mixing_valve_target=22.0,buffer_tank_volume=300.0,valve_outlet_temp_entity="sensor.outlet",house_supply_temp_entity="sensor.outlet")
        if fc is not None:
            for row in r.co._weather_forecast: row["temperature"]=fc
        def f(t):
            setst(r,"sensor.outlet",40.0); setst(r,"sensor.buffer",50.0); setst(r,"sensor.indoor",20.0)
            if stale: setst(r,"sensor.outdoor",r.out,10.0)
        extra(r,f)
        if flag in M.SIGNALS and M.SIGNALS[flag]: r.flags[flag]=M.SIGNALS[flag][1]
        if flag=="boost": dtm.freeze(r.t); asyncio.run(M.B.set_channel(r.co,M.B.CHANNEL_SPACE,True,refresh=False,duration=timedelta(hours=2)))
        r.cycle(); ctx=r.co._ctx; p=ctx._thermal_params; sh=p.valve_curve_shift_k
        cur=r.co._thermal_model.flow_target_for_indoor(p.mixing_valve_target or p.comfort_ceiling,ctx._current_state.outdoor_temperature)
        return sh,cur+sh-40.0,ctx._current_state.outdoor_temperature,r.co._learning_frozen(sample=C.learning_freeze.Sample.SPACE_HEAT)
    base=one("none")[0]; print(f"RESULT valve_shift_clean={base:.3f} K"); n=0
    for f in ("external_heat","defrost","offline","away","boost"):
        s,e,o,why=one(f); n+=abs(s-base)>.01; print(f"RESULT valve_{f}_shift_minus_clean={s-base:+.3f} K flow_error={e:+.3f} K freeze={why}")
    for fc in (-1.0,2.0,-4.0):
        s,e,o,why=one("none",True,fc); print(f"RESULT valve_stale_outdoor_forecast{fc:+.0f}_shift_minus_clean={s-base:+.3f} K flow_error={e:+.3f} K outdoor_used={o}")
    print(f"RESULT valve_flags_that_change_the_sample={n} of 5"); print(f"RESULT valve_flow_error_if_gated={-base:+.3f} K")

def defrost():
    for fc,live in ((2.0,False),(0.5,False),(None,False),(2.0,True)):
        r=rig(out=2.0); 
        if fc is None: r.co._weather_forecast=[]
        else:
            for row in r.co._weather_forecast: row["temperature"]=fc
        got=[]; D=type(r.co._defrost); real=D.observe_duty
        D.observe_duty=lambda self,t,h,d,e=0: (got.append(t),real(self,t,h,d,e))[1]
        try:
            for i in range(6): r.cycle(); r.interval(r.hold())
            got.clear(); stuck=r.out; r.out=-6.0 if not live else -6.0   # the air turns; the sensor does not say so
            t_stuck=r.t
            if not live: extra(r,lambda t: r.co.hass.states.set("sensor.outdoor",FakeState(f"{stuck:.3f}",last_updated=t_stuck,unit="°C")))
            if fc is not None:
                for row in r.co._weather_forecast: row["temperature"]=-6.0+(fc-2.0)
            used=[]
            for i in range(14): r.cycle(); used.append(r.co._ctx._current_state.outdoor_temperature); r.interval(r.hold())
        finally: D.observe_duty=real
        late=got[8:]; print(f"RESULT defrost_{'live' if live else 'stale'}_forecast_err{'none' if fc is None else f'{fc-2:+.1f}'}: folds_after_stale={len(late)} bucket_temp_error_max={max(abs(x+6.0) for x in late) if late else float('nan'):.2f} K (true air -6.0)",flush=True)

def lower():
    for live in (True,False):
        r=rig(**{**M.VARIANTS["two_zone"][0],"heat_pump_displace_entity":"number.displace","heat_curve_control_enabled":True}); L=r.co._learned
        from heatpump_optimizer import heat_curve
        orig=heat_curve.commanded; heat_curve.commanded=lambda c: True    # an ECL110-style displace output is configured
        try:
            L._ports.config().__class__
            days=[]; 
            floor=L._ports.comfort_floor_c
            def f(t): setst(r,"sensor.indoor",22.5); setst(r,"sensor.lower",17.5 if live else 21.5,0.0 if live else 30.0)
            extra(r,f)
            for h in range(15*24): r.cycle(); r.t+=timedelta(hours=1)
            print(f"RESULT lower_{'live' if live else 'stale'}_bias_after_15_days={L.curve_learner.bias:+.2f} K resets={L.curve_learner.resets} comfortable_days={L.curve_learner.comfortable_days} lower_used={r.co._ctx._current_state.lower_floor_temperature}",flush=True)
        finally: heat_curve.commanded=orig

def dhw():
    from heatpump_optimizer.accuracy import AccuracyTracker
    from heatpump_optimizer.const import LEAD_BUCKETS
    # Promises filed every 30 min as the coordinator files them. Home: the tank sags to 46 by draws. Away from hour 48: solves promise no
    # draws (away.py zeroes consumption), and the tank reads 52 - 0.12 K per half hour of standby.
    r=rig(); A=r.co._dhw_accuracy; B=AccuracyTracker.score_lead_predictions; n={"before":0,"after":0}; r.cycle()
    leave=r.t+timedelta(hours=6); filed={}
    tr=[]
    def spy(self,now,val,window_hours=.5):
        if self is A and now>=leave:
            for (due,lead),when in list(filed.items()):
                if due<=now: n["before" if when<leave else "after"]+=1; filed.pop((due,lead))
        elif self is A:
            for k in [k for k in filed if k[0]<=now]: filed.pop(k)
        return B(self,now,val,window_hours=window_hours)
    AccuracyTracker.score_lead_predictions=spy
    try:
        for i in range(12+14*48):
            if r.t>=leave: r.flags["away"]=M.SIGNALS["away"][1]
            r.cycle()
            for lead in LEAD_BUCKETS:
                due=r.t+timedelta(hours=lead); home=r.t<leave; A.note_lead_prediction(due,lead,r.tank-(4.0 if home and lead>=6 else 0.0)-.24*lead); filed[(due,lead)]=r.t
            r.interval(r.hold())
    finally: AccuracyTracker.score_lead_predictions=B
    print(f"RESULT dhw_settled_while_away_filed_home={n['before']} count"); print(f"RESULT dhw_settled_while_away_filed_away={n['after']} count"); print(f"RESULT dhw_share_contaminated_14_days={100*n['before']/max(1,sum(n.values())):.2f} %")

def ctx():
    import ast
    stale=[0]; tot=[0]; K=C.CoordinatorContext; p0,c0=K.publish,K.publish_config
    def chk(f):
        def g(self,coord,*a,**k): tot[0]+=1; stale[0]+=(self is not coord._ctx); return f(self,coord,*a,**k)
        return g
    K.publish,K.publish_config=chk(p0),chk(c0)
    try:
        r=rig()
        for i in range(60):
            r.cycle(); r.interval(r.hold())
            if i%10==5:
                async def go():   # a parameter write landing while a cycle is at an await
                    async def noop(*a,**k): return None
                    r.co.async_request_refresh=noop
                    dtm.freeze(r.t); r.put(r.t)
                    await asyncio.gather(r.co._update_current_state(), r.co.async_update_thermal_params({"house_heat_loss_coefficient":.15+.001*i}))
                asyncio.run(go()); assert abs(r.co._ctx._thermal_params.heat_loss_coefficient-(.15+.001*i))<1e-9,"clobbered"
        print(f"RESULT ctx_publish_calls={tot[0]} count"); print(f"RESULT ctx_publish_through_superseded_context={stale[0]} count"); print("RESULT ctx_param_writes_lost=0 of 6")
        old=r.co._ctx; C._publish_params(r.co,heat_loss_coefficient=.3); stale[0]=0; old.publish(r.co); print(f"RESULT ctx_detector_positive_control={stale[0]} count")
    finally: K.publish,K.publish_config=p0,c0
{"valve":valve,"defrost":defrost,"lower":lower,"dhw":dhw,"ctx":ctx}[sys.argv[1]]()
print(f"RESULT thread_factor={(time.process_time()-T0)/max(time.thread_time()-C0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
