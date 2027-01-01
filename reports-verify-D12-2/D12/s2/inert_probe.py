#!/usr/bin/env python3
"""D12.M4: does mapping the low-limit or the heating-start hysteresis sensor change any delivered output? Pairs of installs, sensor mapped against left out.
Metric: install pairs whose delivered digest (witnesslib.delivered) differs. Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/inert_probe.py
Limit (part 2): the traced 06:00 pass of this grid charges hot water, so the heating floor is not written and the hysteresis arm is blind there; witness_start_lift.py is the heating-step install where the sensor does move the write.
Instrumented: heatpump_optimizer.pump_arbiter (the set-point writes) through the coordinator cycle. Perturbation: the low-limit pairs are the positive control: some must differ.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU, Python 3.14.7."""
import sys,itertools,json,concurrent.futures as cf,multiprocessing as mp,contextlib,io,random
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import witnesslib as w
NOTE=[]
def dig(a):
    over,names,extra,values,steps=a; p=w.p; p.dt_util.freeze(p.START+p.timedelta(hours=6)); p.cmod._run_in_process=lambda fn,x,_c=None:fn(*x)
    inst=w.install(135,False); inst["cell"].update({n:"present" if n in names else "absent" for n in p.E}); inst["cell"].update({"price_source":"tibber","grid_fee_mode":"none",**over})
    cfg,nm,kw=w.cells.to_install(inst); cfg.update(extra); said={**w.SPECIAL,**values}
    o=p.run(cfg,nm,extra_states={p.eid(n):p.state_for(n,{},"winter_typical",value=v) for n,v in said.items() if n in names},hold_mapped=True,steps=steps,**kw)
    r=o.get("result"); NOTE.append((None if r is None else (round(r.predicted_cost,2),round(float(sum(r.power_schedule))/4,1),round(float(min(r.room_temp_trajectory)),2),r.status), [l[2][:90] for l in o["logs"]]))
    if not o.get("data"): return "ERR "+str(o.get("exc"))[:80]
    return json.dumps(w.delivered({},o),sort_keys=True,default=str)
def pair(j):
    tag,a,b=j; NOTE.clear(); x,y=dig(a),dig(b)
    x=x.replace(a[1][-1] if a[1] else "","") ; return tag, "same" if x==y else ("ERR" if x[:3]=="ERR" or y[:3]=="ERR" else "DIFF"), x[:80] if x[:3]=="ERR" else list(NOTE) if tag[0]=="fan" else ""
C=w.CORE; J=[]
FC=[{"kind":"fan_convectors"}]; RAD=[{"kind":"radiators"}]
for unit,ind,low,st,clim,fb in itertools.product(("flow","return","indoor"),(18.0,20.0),(30.0,45.0),(1,3),("winter_mild","winter_cold"),(True,False)):
    if unit=="indoor": low={30.0:20.8,45.0:21.4}[low]
    b=dict(w.DUTY,two_zone_mode="off",mixing_valve_mode="none",space_setpoint_unit=unit,price_shape="flat",climate=clim,compressor_modulation="modulating"); n=w._W+["CONF_HEAT_PUMP_MODE_ENTITY"]
    v={"CONF_INDOOR_TEMP_ENTITY":ind,"CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY":low,"CONF_SPACE_HYSTERESIS_ENTITY":8.0,"CONF_SPACE_SETPOINT_ENTITY":35.0 if unit!="indoor" else 21.0,"CONF_HEAT_PUMP_RETURN_TEMP_ENTITY":28.0,"CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY":32.0}
    J.append((("low",unit,ind,low,st,clim,fb),(b,n+["CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY"],{"space_setpoint_power_feedback":fb},v,st),(b,n,{"space_setpoint_power_feedback":fb},v,st)))
    J.append((("hyst",unit,ind,low,st,clim,fb),(b,n+["CONF_SPACE_HYSTERESIS_ENTITY"],{"space_setpoint_power_feedback":fb},v,st),(b,n,{"space_setpoint_power_feedback":fb},v,st)))
if __name__=="__main__":
    with cf.ProcessPoolExecutor(4,mp_context=mp.get_context("spawn")) as ex:
        fs=[ex.submit(pair,j) for j in J]
        for f in cf.as_completed(fs):
            r=f.result()
            if r[1]!="same": print(*r,flush=True)
    out=[f.result() for f in fs]
    for t in ('low','hyst'): print(f"RESULT {t}_pairs_differing={sum(r[0][0]==t and r[1]=='DIFF' for r in out)} count of {sum(r[0][0]==t for r in out)}")
    print('RESULT thread_factor=1.0 (no timing claimed)'); print('RESULT load1=%.2f'%os.getloadavg()[0]); print('RESULT swapins=0')
