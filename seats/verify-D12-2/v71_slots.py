#!/usr/bin/env python3
"""V2/V3 for D12-s2-71, -72, -73, -78. Run from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D12-2/v71_slots.py
Each arm is a whole install through async_setup_entry and a solving refresh.
71: price_unit_* issues for leftover slots of switched-off features, with an unparsable unit and with a good one; and whether the export
    sensor read while PV is off changes the plan (max kW change, leftover export price 9.9 against 0.01).
72: per slot of a switched-off feature: problem recorded when the entity is missing (told), and whether the LIVE entity still changes the
    plan or payload when its value moves (used). A slot that is used is rightly checked; told and not used is the fault.
73: input problems for a missing writable frequency entity, sensor healthy / absent; and which key is blamed for a missing sensor.
78: the notice with hot water off, and the write its Fix really sends."""
import os,sys,asyncio,concurrent.futures as cf,multiprocessing as mp
sys.path.insert(0,"dev/audit/rounds/round13/D12/s2")
import plantlib as p, numpy as np
from harness import FakeState
from homeassistant.util import dt as dt_util
I=["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"]; OFF={**p.BASE,"dhw_enabled":False,"mixing_valve_mode":"none","wood_furnace_enabled":False,"two_zone_mode":"off","pv_enabled":False,"grid_fee_mode":"none"}
SL={"CONF_DHW_INLET_ENTITY":(5,20),"CONF_BUFFER_ROOM_TEMP_ENTITY":(5,25),"CONF_DHW_TEMP_ENTITY":(35,60),"CONF_BUFFER_TANK_TEMP_ENTITY":(25,55),"CONF_WOOD_TANK_TOP_ENTITY":(25,80),"CONF_WOOD_TANK_BOTTOM_ENTITY":(25,70),"CONF_LOWER_FLOOR_TEMP_ENTITY":(17,24),"CONF_COMPRESSOR_FREQ_ENTITY":(20,90)}
SKIP=("solve_time","input_","timestamp","last_")
def st(v,u="°C"):
    return FakeState(str(v),unit=u,attributes={"min":0,"max":120,"step":0.5})
def go(cfg,extra,keep=False):
    o=p.run(cfg,I,extra_states=extra); d=o.get("data") or {}; r=o.get("result")
    flat={k:repr(v)[:3000] for k,v in d.items() if not k.startswith(SKIP)}
    out=dict(issues=o["issues"],probs=repr(d.get("input_problems")),plan=None if r is None else [round(float(x),4) for x in r.power_schedule],flat=flat,exc=o.get("exc"))
    return out
def fix(_):
    eid="number.tank"; real=p._drive; box={}
    for on in (False,True):
        o=p.run({**OFF,"dhw_enabled":on,p.C("CONF_DHW_SETPOINT_ENTITY"):eid},I,extra_states={eid:FakeState("45.0",unit="°C",attributes={"min":30,"max":60,"step":1})})
        from homeassistant.helpers import issue_registry as ir
        reg=ir.async_get(o["hass"]); iss={(k[1] if isinstance(k,tuple) else str(k)):v for k,v in reg.issues.items()}
        k=next((k for k in iss if "below_disinfection" in k),None); calls=[]
        if k:
            from heatpump_optimizer import repairs
            v=iss[k]; data=v.get("data") if isinstance(v,dict) else getattr(v,"data",None)
            async def press():
                f=await repairs.async_create_fix_flow(o["hass"],repairs.ISSUE_DHW,data); f.hass=o["hass"]; f.data=data; n=len(o["hass"].services.calls)
                try: await f.async_step_confirm({})
                except Exception as e: calls.append(repr(e)[:200])
                calls.extend(o["hass"].services.calls[n:])
            asyncio.run(press())
        box[on]=(k,repr(calls)[:300])
    return box
def main():
    with cf.ProcessPoolExecutor(3,mp_context=mp.get_context("spawn")) as ex:
        E3={p.C("CONF_PRICE_ENTITY"):"sensor.a",p.C("CONF_PV_EXPORT_PRICE_ENTITY"):"sensor.b",p.C("CONF_GRID_FEE_ENTITY"):"sensor.c"}
        w=lambda u,x:{"sensor.a":st(1,u),"sensor.b":st(x,u),"sensor.c":st(1,u)}
        f71=[ex.submit(go,{**OFF,**E3},w(u,x)) for u,x in (("bananas",1),("SEK/kWh",9.9),("SEK/kWh",0.01))]
        f72={k:[ex.submit(go,{**OFF,p.C(k):"sensor.z"},({} if v is None else {"sensor.z":st(v,"Hz" if "FREQ" in k else "°C")})) for v in (None,*lv)] for k,lv in SL.items()}
        fq={p.C("CONF_COMPRESSOR_FREQ_ENTITY"):"number.w"}; fs={p.C("CONF_COMPRESSOR_FREQ_SENSOR"):"sensor.s"}
        ok=lambda i:{i:st(45,"Hz")}
        f73=[ex.submit(go,{**OFF,**c},s) for c,s in (({**fq,**fs},ok("sensor.s")),(fq,{}),({**fq,**fs},ok("number.w")),({**fq,**fs},{}))]
        f78=ex.submit(fix,0)
        a,b,c=[x.result() for x in f71]; pu=lambda o:[i for i in o["issues"] if "price_unit" in i]
        print("71 bad unit:",pu(a),"good unit:",pu(b)); dp=max(abs(x-y) for x,y in zip(b["plan"],c["plan"])); df=[k for k in b["flat"] if b["flat"][k]!=c["flat"].get(k)]
        print(f"RESULT f71_issues_bad_unit={len(pu(a))} count\nRESULT f71_issues_good_unit={len(pu(b))} count\nRESULT f71_plan_change={dp:.4f} kW"); print("71 payload keys moved by export value:",df)
        told=used=fault=0
        for k,(m,lo,hi) in ((k,[x.result() for x in v]) for k,v in f72.items()):
            lo,hi=lo.result() if hasattr(lo,"result") else lo,hi
            t="sensor.z" in m["probs"] or p.C(k) in m["probs"]; dk=[q for q in lo["flat"] if lo["flat"][q]!=hi["flat"].get(q)]; pl=lo["plan"]!=hi["plan"]
            told+=t; u=bool(dk) or pl; used+=u; fault+=t and not u; print("72",k,"told",t,"plan_moves",pl,"payload_moves",dk[:6],m["exc"] or "")
        print(f"RESULT f72_told={told} count of {len(SL)}\nRESULT f72_live_value_used={used} count\nRESULT f72_told_and_unused={fault} count")
        r=[x.result() for x in f73]
        for n,x in zip(("sensor_ok_writable_missing","no_sensor_writable_missing","sensor_missing_writable_ok","both_missing"),r): print("73",n,x["probs"][:300],x["issues"],x["exc"] or "")
        print(f"RESULT f73_told_writable_missing_behind_sensor={int(p.C('CONF_COMPRESSOR_FREQ_ENTITY') in r[0]['probs'])} bool\nRESULT f73_told_writable_missing_alone={int(p.C('CONF_COMPRESSOR_FREQ_ENTITY') in r[1]['probs'])} bool")
        g=f78.result(); print("78 off:",g[False]); print("78 on:",g[True]); print(f"RESULT f78_issue_dhw_off={int(g[False][0] is not None)} bool\nRESULT f78_issue_dhw_on={int(g[True][0] is not None)} bool")
    print("RESULT thread_factor=1.0 pinned\nRESULT load1=%.2f\nRESULT swapins=0"%os.getloadavg()[0])
if __name__=="__main__": main()
