"""The hot-water disinfection cycle in closed loop over the D12 rows, and the first plan after a restart.

    python3 dev/audit/harnesses/disinfection_cycle.py [--tree <path>] [--hours 6] [--only <substring,...>] [--jobs 2] [--restart] [--null-plan]

Metric: per row of plant x configuration, each minute of --hours: the first minute the boost is active and the minute the
cycle is credited, the minutes of hot-water and space duty, the tank peak, the lowest and mean room temperature, and a
digest of the planned actions at each solve; ``on`` marks a combi store (C) or a wood coil (W), ``s`` is wall seconds.
Second metric (--restart): per stored state of the tank reading, the level the first plan uses, the level published and
the hot water planned over 3 h and 24 h.
Third metric (--null-plan): per state of tank, outdoor and days since the cycle, a hash of the whole first plan, for the tree
as it stands.
Null control: the rows named NULL (full rate in mild weather; cycle not due), and "reading 40" under --restart.
--tree runs another checkout's production code and plants; --only keeps the rows whose name holds any substring.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import asyncio
import json
import logging
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
from itertools import repeat
from pathlib import Path

logging.disable(logging.CRITICAL)


def enter(tree):
    """Run on `tree`'s production code and test plants; also the workers' initializer."""
    os.chdir(tree)
    sys.path[:0] = [str(Path(tree) / p) for p in ("tests", "tests/hastub", "custom_components")]


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


def guard_for(params, config, action, plan_start, plan_tank):
    """The tree's real ``LegionellaGuard`` with no coordinator around it: nothing saved, no switch, no block.

    ``plan_start`` gives where the grid of the plan in force starts and ``plan_tank`` its tank trajectory, which the
    coordinator hands over with the action as the tree's own ``legionella.planned_cycle`` reads them; a tree with no such
    function is handed the start alone.
    """
    from harness import FakeHass
    from types import SimpleNamespace
    from heatpump_optimizer import legionella
    from heatpump_optimizer.disinfection import DisinfectionSwitch

    def handed():
        start = plan_start()
        planned = getattr(legionella, "planned_cycle", None)
        if planned is None:
            return {**action, "plan_start": start}
        plan = None if start is None else SimpleNamespace(timestamps=[start], dhw_temp_trajectory=plan_tank())
        return {**action, **planned(plan, params)}

    guard = legionella.LegionellaGuard(FakeHass(), "guarded", lambda: params, {**config, "dhw_temp_entity": "sensor.tank"},
                            action=handed,
                            disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None), dhw_blocked=lambda: False)

    async def no_save():
        return None

    guard.async_save = no_save
    return guard


FREE={"dhw_free_disinfection_enabled":True}
SW={"dhw_disinfection_switch_entity":"switch.prog","dhw_disinfection_mode":"control"}
# 300 L of store and the 30 L potable default, as the two tanks of one combi store.
COMBI={"combi_store":"unasked","buffer_tank_volume":165.0,"dhw_tank_volume":165.0,"buffer_cooling_rate":0.1873907182787921,"dhw_cooling_rate":0.1873907182787921}
ROWS=[ # name, extra config, plant: top K/h, loss K/h, outdoor, cadence min, due
 ("tank alone, slow top, cold, 28",FREE,(15,1.0,-12,28,1)),
 ("tank alone, slow top, cold, 28, instant credit",{},(15,1.0,-12,28,1)),
 ("tank alone, very slow top, cold, 28",FREE,(8,1.0,-12,28,1)),
 ("tank alone, readings each minute",FREE,(15,1.0,-12,28,1,"minute")),
 ("tank alone, solve every 15",FREE,(15,1.0,-12,15,1)),
 ("tank alone, tops out at 57",FREE,(15,1.0,-12,28,1,"cap57")),
 ("tank alone, tops out at 59.0",FREE,(15,1.0,-12,28,1,"cap590")),
 ("tank alone, tops out at 59.2",FREE,(15,1.0,-12,28,1,"cap592")),
 ("tank alone, tops out at 59.4",FREE,(15,1.0,-12,28,1,"cap594")),
 ("tank alone, tops out at 59.2, whole deg sensor",FREE,(15,1.0,-12,28,1,"cap592 whole")),
 ("tank alone, tops out at 59.2, half deg sensor",FREE,(15,1.0,-12,28,1,"cap592 half")),
 ("week: tops out at 57, taps",FREE,(15,1.0,-12,28,1,"cap57 taps")),
 ("week: tops out at 57, taps, house with room to spare",FREE,(15,1.0,0,28,1,"cap57 taps")),
 ("week: max outlet 57, disinfection on",{**FREE,"heat_pump_max_outlet_temp":57.0},(15,1.0,-12,28,1,"cap57 taps")),
 ("combi store, max outlet 57",{**FREE,**COMBI,"mixing_valve_mode":"manual","heat_pump_max_outlet_temp":57.0},(15,1.0,-12,28,1,"cap57")),
 ("wood coil in tank, max outlet 57",{**FREE,"dhw_wood_coil_enabled":True,"wood_furnace_enabled":True,"wood_tank_top_entity":"sensor.wood","mixing_valve_mode":"manual","two_zone_mode":"on","heat_pump_max_outlet_temp":57.0},(15,1.0,-12,28,1,"cap57")),
 ("immersion heater, max outlet 57",{**FREE,"heat_pump_dhw_booster_entity":"binary_sensor.boost","immersion_feedback_enabled":True,"heat_pump_max_outlet_temp":57.0},(25,1.0,-12,28,1,"cap57")),
 ("own programme, control, max outlet 57",{**FREE,**SW,"heat_pump_max_outlet_temp":57.0},(15,1.0,-12,28,1,"cap57")),
 ("week, disinfection off: taps",{**FREE,"dhw_legionella_enabled":False},(15,1.0,-12,28,1,"cap57 taps")),
 ("week, disinfection off: taps, house with room to spare",{**FREE,"dhw_legionella_enabled":False},(15,1.0,0,28,1,"cap57 taps")),
 ("NULL full rate, mild",FREE,(40,.2,8,28,1)),
 ("NULL cycle not due",FREE,(15,1.0,-12,28,0)),
 ("combi store",{**FREE,**COMBI,"mixing_valve_mode":"manual"},(15,1.0,-12,28,1)),
 ("tank_in_tank combi store",{**FREE,**COMBI,"combi_store":"tank_in_tank","mixing_valve_mode":"manual"},(15,1.0,-12,28,1)),
 ("wood coil in tank",{**FREE,"dhw_wood_coil_enabled":True,"wood_furnace_enabled":True,"wood_tank_top_entity":"sensor.wood","mixing_valve_mode":"manual","two_zone_mode":"on"},(15,1.0,-12,28,1)),
 ("two_tank_4way",{**FREE,"topology_layout":"two_tank_4way","wood_furnace_enabled":True,"wood_tank_top_entity":"sensor.wood","mixing_valve_mode":"manual","two_zone_mode":"on"},(15,1.0,-12,28,1)),
 ("smart_read mixing",{**FREE,"mixing_valve_mode":"smart_read","two_zone_mode":"on","buffer_tank_volume":300.0},(15,1.0,-12,28,1)),
 ("duty mode observe",{**FREE,"pump_duty_mode":"observe"},(15,1.0,-12,28,1)),
 ("duty mode off",{**FREE,"pump_duty_mode":"off"},(15,1.0,-12,28,1)),
 ("cooling season, 30 C",FREE,(15,1.0,30,28,1)),
 ("no tank sensor, hot water on",{**FREE,"dhw_temp_entity":None},(15,1.0,-12,28,1)),
 ("immersion heater",{**FREE,"heat_pump_dhw_booster_entity":"binary_sensor.boost","immersion_feedback_enabled":True},(25,1.0,-12,28,1)),
 ("own programme, control",{**FREE,**SW},(15,1.0,-12,28,1)),
 ("no hot water",{"dhw_enabled":False,"dhw_temp_entity":None},(15,1.0,-12,28,0)),
]
def run(row, H):
    from plants import _r9f13_make,_R9F13_NOW as N0
    from harness import FakeState
    from homeassistant.util import dt
    from heatpump_optimizer import pump_arbiter
    from heatpump_optimizer.plan_step import plan_step_index
    name,extra,pl=row; topr,loss,out,every,due=pl[:5]; kind=pl[5] if len(pl)>5 else ""
    dt.freeze(N0); cfg={"dhw_enabled":True,"dhw_temp_entity":"sensor.tank",**extra}; cfg={k:v for k,v in cfg.items() if v is not None}
    hass,entry,co=_r9f13_make("mx",cfg); g=co._legionella
    if H>24:  # a life longer than the rig's own series
        co._price_feed.rows=[{**co._price_feed.rows[h%24],"starts_at":(N0+timedelta(hours=h-2)).isoformat()} for h in range(int(H)+50)]
        co._weather.rows=[{**co._weather.rows[0],"datetime":(N0+timedelta(hours=h)).isoformat()} for h in range(int(H)+48)]
    for w in co._weather.rows: w["temperature"]=float(out)
    S=lambda e,v:hass.states.set(e,FakeState(v)); S("sensor.outdoor",str(float(out))); S("switch.prog","off"); S("sensor.wood","30.0"); S("binary_sensor.boost","off")
    async def flip(call): S(call.data["entity_id"],"on" if call.service=="turn_on" else "off")
    for s in("turn_on","turn_off"): hass.services.async_register("homeassistant",s,flip)
    tokens=set(kind.split()); T,R=45.0,21.0
    cap={"cap57":57.0,"cap590":59.0,"cap592":59.2,"cap594":59.4}.get(kind.split()[0] if kind else "",63.0)
    fmt=(lambda v:f"{round(v):.0f}") if "whole" in tokens else (lambda v:f"{round(v*2)/2:.1f}") if "half" in tokens else (lambda v:f"{v:.1f}")
    hotm=0; spm=0; rmin=R; rsum=0.0; cred=None; first=None; acts=[]; days={}; peak=T; UA=.18; C=9.0; short=0.0; under=0.0; taps="taps" in tokens
    low=float(co._ctx._thermal_params.dhw_min_temp); cold=float(co._ctx._opt_config.min_temp)
    wins=list(co._ctx._thermal_params.dhw_windows or ()); miss_in=0.0; miss_out=0.0; attempts=0; last_a=None
    async def go():
        nonlocal short,miss_in,miss_out,under,T,R,hotm,spm,rmin,rsum,cred,first,peak,attempts,last_a
        g.last_cycle=N0-timedelta(days=8 if due else 1); old=g.last_cycle; g.attempt=None
        for m in range(int(H*60)):
            t=N0+timedelta(minutes=m); dt.freeze(t); S("sensor.tank",fmt(T)); S("sensor.indoor",f"{R:.2f}")
            if m%every==0: await co._async_update_data()
            elif hasattr(g,"async_sample"): await g.async_sample()
            elif kind=="minute": await g.async_track(float(fmt(T)))
            if cred is None and g.last_cycle!=old: cred=m
            if first is None and g.boost_active: first=m
            if g.attempt is not None and g.attempt!=last_a: attempts+=1; last_a=g.attempt
            inp=co.arbiter_inputs(); d=pump_arbiter._step_duty(co,inp,t)
            if m%every==0: acts.append([d,round((co._current_action or {}).get("power",0),3),round((co._current_action or {}).get("dhw_power") or 0,3)])
            if taps and t.minute==0 and t.hour in (6,19): T-=(T-10)*.2  # a fifth of the tank, morning and evening
            tank,space=d=="dhw",d=="space"
            if d=="both":
                r=co._optimization_result; i=plan_step_index(r,t); a=float(r.dhw_power_schedule[i]) if i is not None else 1; b=float(r.power_schedule[i]) if i is not None else 1
                tank=(t.minute%15)<15*(a/(a+b) if a+b>0 else .5); tank=tank and T<cap-.05; space=not tank
            if tank and T<cap: T=min(cap,T+(topr if T>=50 else 40)/60)
            hotm+=tank; spm+=space; T-=loss/60; R+=((6.5 if space else 0)-UA*(R-out))/C/60; peak=max(peak,T)
            miss=max(low-T,0)/60; short+=miss; hr=t.hour+t.minute/60.0
            if any(a<=hr<b for a,b in wins): miss_in+=miss
            else: miss_out+=miss
            days[m//1440]=days.get(m//1440,0.0)+miss; under+=max(cold-R,0)/60; rmin=min(rmin,R); rsum+=R
    t0=time.time()
    try: asyncio.run(go())
    except Exception as e: return name,{"ERR":repr(e)[:200]}
    import hashlib
    pp=co._ctx._thermal_params
    iss=[i[2].get("translation_key") for i in getattr(hass,"issues",[]) if i[1] in ("dhw_legionella_unreachable","dhw_legionella_unverified")]
    return name,dict(on="".join(c for c,x in (("C",pp.one_store),("W",pp.dhw_coil_active)) if x),first=first,credited=cred,attempts=attempts,notice=iss[-1] if iss else None,hot_min=hotm,space_min=spm,peak=round(peak,1),water_short=round(short,2),missed_in=round(miss_in,2),missed_out=round(miss_out,2),**({"water_short_days":[round(days[k],1) for k in sorted(days)]} if H>24 else {}),room_under=round(under,2),room_min=round(rmin,2),room_avg=round(rsum/(H*60),2),plan=hashlib.sha1(json.dumps(acts).encode()).hexdigest()[:8],s=round(time.time()-t0))


def restart(kind):
    from datetime import timedelta
    from plants import _r9f13_make,_R9F13_NOW as N
    from harness import FakeState
    from homeassistant.util import dt
    dt.freeze(N); hass,entry,co=_r9f13_make("rs_"+kind.replace(" ","_"),{"dhw_enabled":True,"dhw_temp_entity":"sensor.tank"})
    hass.states.set("sensor.tank",FakeState("40.0" if kind=="reading 40" else "unavailable"))
    if kind=="kept 40, 1 h old":
        try:
            from heatpump_optimizer import tank_memory as t
            co._ctx.tanks.records["dhw"]=t._Kept(40.0,N-timedelta(hours=1),"sensor.tank")
        except ImportError: pass
    d=asyncio.run(co._async_update_data()); r=co._optimization_result
    k=[float(x) for x in r.dhw_power_schedule]
    print(f"{kind:18s} level used {co._ctx._current_state.dhw_temperature:5.1f}  published {d.get('dhw_temperature')}  hot water planned, first 3 h {sum(k[:12])*.25:.2f} kWh, 24 h {sum(k)*.25:.2f} kWh")


def null_plan(T,out,days):
    import hashlib
    from datetime import timedelta
    from plants import _r9f13_make,_R9F13_NOW as N
    from harness import FakeState
    from homeassistant.util import dt
    dt.freeze(N); hass,entry,co=_r9f13_make(f"np{T}{out}{days}",{"dhw_enabled":True,"dhw_temp_entity":"sensor.tank"})
    for w in co._weather.rows: w["temperature"]=float(out)
    hass.states.set("sensor.outdoor",FakeState(str(float(out)))); hass.states.set("sensor.tank",FakeState(str(T)))
    g=co._legionella; g.last_cycle=N-timedelta(days=days)
    asyncio.run(co._async_update_data()); r=co._optimization_result
    b=repr([[float(x) for x in r.dhw_power_schedule],[float(x) for x in r.power_schedule],list(r.dhw_reasons)])
    return hashlib.sha1(b.encode()).hexdigest()[:10]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", type=Path, default=repo_root(__file__))
    ap.add_argument("--hours", type=float, default=6.0)
    ap.add_argument("--only")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--restart", action="store_true")
    ap.add_argument("--null-plan", action="store_true")
    args = ap.parse_args()
    tree = args.tree.resolve()
    if args.restart:
        enter(tree)
        for k in("reading 40","kept 40, 1 h old","nothing stored"):
            restart(k)
        return 0
    if args.null_plan:
        enter(tree)
        for T,out,days in((45.0,-12,8),(52.0,8,8),(48.0,-3,6.5),(50.0,0,1)):
            print(T,out,days,null_plan(T,out,days),flush=True)
        return 0
    rows = [r for r in ROWS if not args.only or any(o in r[0] for o in args.only.split(","))]
    with ProcessPoolExecutor(args.jobs, initializer=enter, initargs=(tree,)) as p:
        for n, r in p.map(run, rows, repeat(args.hours)):
            print(f"{n:48s}", json.dumps(r), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
