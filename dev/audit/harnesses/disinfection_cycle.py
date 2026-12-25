"""The hot-water disinfection cycle in closed loop over the D12 rows, and the first plan after a restart.

    python3 dev/audit/harnesses/disinfection_cycle.py [--tree <path>] [--hours 6] [--only <substring,...>] [--jobs 2] [--restart] [--null-plan]

Metric: per row of plant x configuration, each minute of --hours: the first minute the boost is active and the minute the
cycle is credited, the minutes of hot-water and space duty, the tank peak, the lowest and mean room temperature, and a
digest of the planned actions at each solve; ``on`` marks a combi store (C) or a wood coil (W), ``s`` is wall seconds.
The slab rows run 32 h on a combi store the slab draws from unvalved (``on`` S), solved every 8 h and re-cut from
that plan each quarter hour: the minute of the credit, the tries (boosts opened) and the pump's heat into the store while a cycle was held.
A row with a draw loses that many kelvin from the store at that minute.
Second metric (--restart): per stored state of the tank reading, the level the first plan uses, the level published and
the hot water planned over 3 h and 24 h.
Third metric (--null-plan): per state of tank, outdoor and days since the cycle, a hash of the whole first plan, with
the full climb rate learned and with nothing learned.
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


def guard_for(params, config, action, plan_from):
    """The tree's real ``LegionellaGuard`` with no coordinator around it: nothing saved, no switch, no block.

    ``plan_from`` is the coordinator's: where the grid of the plan in force starts. A tree whose guard does not take it runs without.
    """
    import inspect
    from harness import FakeHass
    from heatpump_optimizer.disinfection import DisinfectionSwitch
    from heatpump_optimizer.legionella import LegionellaGuard
    takes = "plan_from" in inspect.signature(LegionellaGuard).parameters
    guard = LegionellaGuard(FakeHass(), "guarded", lambda: params, {**config, "dhw_temp_entity": "sensor.tank"}, action=lambda: action,
                            disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None), dhw_blocked=lambda: False,
                            **({"plan_from": plan_from} if takes else {}))

    async def no_save():
        return None

    guard.async_save = no_save
    return guard


FREE={"dhw_free_disinfection_enabled":True}
SW={"dhw_disinfection_switch_entity":"switch.prog","dhw_disinfection_mode":"control"}
ROWS=[ # name, extra config, plant: top K/h, loss K/h, outdoor, cadence min, due
 ("tank alone, slow top, cold, 28",FREE,(15,1.0,-12,28,1)),
 ("tank alone, slow top, cold, 28, instant credit",{},(15,1.0,-12,28,1)),
 ("tank alone, very slow top, cold, 28",FREE,(8,1.0,-12,28,1)),
 ("tank alone, readings each minute",FREE,(15,1.0,-12,28,1,"minute")),
 ("tank alone, solve every 15",FREE,(15,1.0,-12,15,1)),
 ("tank alone, tops out at 57",FREE,(15,1.0,-12,28,1,"cap57")),
 ("NULL full rate, mild",FREE,(40,.2,8,28,1)),
 ("NULL cycle not due",FREE,(15,1.0,-12,28,0)),
 ("combi store",{**FREE,"dhw_combi_tank_enabled":True,"buffer_tank_volume":300.0,"mixing_valve_mode":"manual"},(15,1.0,-12,28,1)),
 ("wood coil in tank",{**FREE,"dhw_wood_coil_enabled":True,"wood_furnace_enabled":True,"wood_tank_top_entity":"sensor.wood","mixing_valve_mode":"manual","two_zone_mode":"on"},(15,1.0,-12,28,1)),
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
    for w in co._weather_forecast: w["temperature"]=float(out)
    S=lambda e,v:hass.states.set(e,FakeState(v)); S("sensor.outdoor",str(float(out))); S("switch.prog","off"); S("sensor.wood","30.0"); S("binary_sensor.boost","off")
    async def flip(call): S(call.data["entity_id"],"on" if call.service=="turn_on" else "off")
    for s in("turn_on","turn_off"): hass.services.async_register("homeassistant",s,flip)
    T,R=45.0,21.0; cap={"cap57":57.0}.get(kind,63.0); hotm=0; spm=0; rmin=R; rsum=0.0; cred=None; first=None; acts=[]; peak=T; UA=.18; C=9.0
    async def go():
        nonlocal T,R,hotm,spm,rmin,rsum,cred,first,peak
        g.last_cycle=N0-timedelta(days=8 if due else 1); old=g.last_cycle; g.attempt=None
        for m in range(int(H*60)):
            t=N0+timedelta(minutes=m); dt.freeze(t); S("sensor.tank",f"{T:.1f}"); S("sensor.indoor",f"{R:.2f}")
            if m%every==0: await co._async_update_data()
            elif hasattr(g,"async_sample"): await g.async_sample()
            elif kind=="minute": await g.async_track(round(T,1))
            if cred is None and g.last_cycle!=old: cred=m
            if first is None and g.boost_active: first=m
            inp=co.arbiter_inputs(); d=pump_arbiter._step_duty(co,inp,t)
            if m%every==0: acts.append([d,round((co._current_action or {}).get("power",0),3),round((co._current_action or {}).get("dhw_power") or 0,3)])
            tank,space=d=="dhw",d=="space"
            if d=="both":
                r=co._optimization_result; i=plan_step_index(r,t); a=float(r.dhw_power_schedule[i]) if i is not None else 1; b=float(r.power_schedule[i]) if i is not None else 1
                tank=(t.minute%15)<15*(a/(a+b) if a+b>0 else .5); tank=tank and T<cap-.05; space=not tank
            if tank and T<cap: T=min(cap,T+(topr if T>=50 else 40)/60)
            hotm+=tank; spm+=space; T-=loss/60; R+=((6.5 if space else 0)-UA*(R-out))/C/60; peak=max(peak,T); rmin=min(rmin,R); rsum+=R
    t0=time.time()
    try: asyncio.run(go())
    except Exception as e: return name,{"ERR":repr(e)[:200]}
    import hashlib
    pp=co._ctx._thermal_params
    return name,dict(on="".join(c for c,x in (("C",pp.combi_tank_active),("W",pp.dhw_coil_active)) if x),first=first,credited=cred,hot_min=hotm,space_min=spm,peak=round(peak,1),room_min=round(rmin,2),room_avg=round(rsum/(H*60),2),plan=hashlib.sha1(json.dumps(acts).encode()).hexdigest()[:8],s=round(time.time()-t0))


#: A store plant: the pump charges the combi store and the slab draws UA_slab x (store - slab) from it all the time.
PIPED={"dhw_combi_tank_enabled":True,"buffer_tank_volume":300.0,"mixing_valve_mode":"manual","two_zone_mode":"on","topology_layout":"valve_upper_direct_slab",**FREE}
SLAB_HOURS,HP_KW,SLAB_KWH_PER_K,SLAB_ROOM_KW_PER_K=32,6.0,3.0,0.6
SLAB_ROWS=[ # name, extra config, UA_slab kW/K[, one draw: (minute, kelvin)]
 ("slab on combi store, coil, limit 50",{"dhw_setpoint":50.0},0.3),
 ("slab on combi store, coil, limit 52",{"dhw_setpoint":52.0},0.3),
 ("slab on tank-in-tank, limit 55",{"dhw_combi_tank_type":"tank_in_tank","dhw_setpoint":55.0},0.3),
 ("NULL slab on combi store, small draw",{"dhw_setpoint":52.0},0.03),
 ("slab UA 0.15, limit 52, 5 K draw at 60",{"dhw_setpoint":52.0},0.15,(60,5.0)),
 ("slab UA 0.15, limit 52, 9 K draw at 60",{"dhw_setpoint":52.0},0.15,(60,9.0)),
 ("slab cannot reach, limit 52, 9 K draw at 60",{"dhw_setpoint":52.0},0.3,(60,9.0)),
]
def run_slab(row, H):
    """``SLAB_HOURS`` of one row whatever --hours; ``heat_kwh`` is the pump's heat into the store while a cycle is held."""
    from plants import _r9f13_make,_R9F13_NOW as N0
    from harness import FakeState
    from homeassistant.util import dt
    from heatpump_optimizer import pump_arbiter
    name,extra,ua,*draw=row; drawn_at,drawn_k=draw[0] if draw else (-1,0.0); dt.freeze(N0); hass,entry,co=_r9f13_make("sl",{"dhw_enabled":True,"dhw_temp_entity":"sensor.tank",**PIPED,**extra}); g=co._legionella
    for w in co._weather_forecast: w["temperature"]=-5.0
    S=lambda e,v:hass.states.set(e,FakeState(v)); S("sensor.outdoor","-5.0"); S("sensor.indoor","21.0")
    T,Ts,cred,tries,kwh,peak=45.0,30.0,None,0,0.0,45.0
    async def go():
        nonlocal T,Ts,cred,tries,kwh,peak
        g.last_cycle=N0-timedelta(days=8); old=g.last_cycle; g.attempt=None; was=held=False
        for m in range(SLAB_HOURS*60):
            t=N0+timedelta(minutes=m); dt.freeze(t); T-=drawn_k if m==drawn_at else 0.0; S("sensor.tank",f"{T:.1f}")
            if m%480==0: await co._async_update_data()
            elif m%15==0: co._cut_action(); await co._async_step_tail()
            else:
                await g.async_sample()
                if held and not g.holding and g.boost_active: await g.follower.async_follow(); co._cut_action()
            held=g.holding; tries+=g.boost_active and not was; was=g.boost_active
            if cred is None and g.last_cycle!=old: cred=m
            duty=pump_arbiter._step_duty(co,co.arbiter_inputs(),t)
            q_hp=HP_KW if duty in("dhw","space","both") and T<63.0 else 0.0
            q=max(0.0,ua*(T-Ts)); cap=co._ctx._thermal_params.dhw_store.capacity_kwh_per_c
            T+=(q_hp-q)/cap/60-.2/60; Ts+=(q-SLAB_ROOM_KW_PER_K*(Ts-21.0))/SLAB_KWH_PER_K/60; peak=max(peak,T); kwh+=q_hp/60 if held else 0.0
    t0=time.time()
    try: asyncio.run(go())
    except Exception as e: return name,{"ERR":repr(e)[:200]}
    pp=co._ctx._thermal_params
    return name,dict(on="".join(c for c,x in (("C",pp.combi_tank_active),("S",pp.slab_fed_direct)) if x),credited=cred,tries=tries,heat_kwh=round(kwh,1),peak=round(peak,1),s=round(time.time()-t0))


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


def null_plan(T,out,days,learned):
    import hashlib
    from datetime import timedelta
    from plants import _r9f13_make,_R9F13_NOW as N
    from harness import FakeState
    from homeassistant.util import dt
    dt.freeze(N); hass,entry,co=_r9f13_make(f"np{T}{out}{days}{learned}",{"dhw_enabled":True,"dhw_temp_entity":"sensor.tank"})
    for w in co._weather_forecast: w["temperature"]=float(out)
    hass.states.set("sensor.outdoor",FakeState(str(float(out)))); hass.states.set("sensor.tank",FakeState(str(T)))
    g=co._legionella; g.last_cycle=N-timedelta(days=days)
    if learned and hasattr(g,"top_climb"): g.top_climb.rate=1000.0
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
            print(T,out,days,"learned full",null_plan(T,out,days,True),"| unlearned",null_plan(T,out,days,False),flush=True)
        return 0
    rows = [r for r in ROWS if not args.only or any(o in r[0] for o in args.only.split(","))]
    with ProcessPoolExecutor(args.jobs, initializer=enter, initargs=(tree,)) as p:
        slab = [r for r in SLAB_ROWS if not args.only or any(o in r[0] for o in args.only.split(","))]
        for each, chosen in ((run, rows), (run_slab, slab)):
            for n, r in p.map(each, chosen, repeat(args.hours)):
                print(f"{n:48s}", json.dumps(r), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
