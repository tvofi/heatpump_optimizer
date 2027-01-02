"""Review runs of the pause as a row, on the hold ledger joined with the timed wish."""
import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
from common import *
from heatpump_optimizer import away as am
P=lambda r,h: w.Wish("pause","house",None,r.now+h*H)
def ledger(r):
    rec=off_restore._RECORDS.get(r.entry)
    return [] if rec is None else sorted({h.entity_id for h in rec.armed.values()}|{h.entity_id for h in (x[1] for x in rec.left)})
def shown(r):
    e=r.ents; cl=next(v for v in e.values() if type(v).__name__=="HeatPumpOptimizerClimate"); sw=next(v for v in e.values() if type(v).__name__=="OptimizerEnableSwitch")
    return dict(force=r.c.plan_mode,chosen=r.c.mode,thermostat=str(cl.hvac_mode),action=str(cl.hvac_action),preset=cl.preset_mode,switch=sw.is_on,cl=cl,sw=sw)
def s(d): return {k:v for k,v in d.items() if k not in("cl","sw")}
class Stop(BaseException): pass
async def crash():
    """Home Assistant dies between the saved pause and the hand-back; back inside the pause, and past its end."""
    for mode in ("economy","comfort","boost"):
        for down in (10,90):
            r=await up(); await r.call("set_mode",{"mode":mode}); await r.settle(); await r.cycle(30); before=ledger(r); r.writes()
            w.book_of(r.c).put(P(r,1)); await boost.persist(r.c)
            await r.restart(down); a=(r.c.plan_mode,ledger(r),W(r)); await r.cycle(30); b=(r.c.plan_mode,ledger(r),W(r)); await r.cycle(30,2); c=(r.c.plan_mode,ledger(r))
            row("stop before the hand-back,",mode,"down",down,"| held",len(before),"| start",a,"| +30",b,"| +90",c,"chosen",r.c.mode,"err",r.errors[:1])
async def surface():
    """What is shown in a pause, and what the on-switch and thermostat do there."""
    r=await up(); await r.call("set_mode",{"mode":"economy"}); await r.settle()
    row("before",s(shown(r)))
    await ask(r,P(r,3)); row("in the pause",s(shown(r)), (r.c.data or {}).get("mode"),(r.c.data or {}).get("mode_in_force"))
    x=shown(r)["sw"]; await x.async_turn_on(); await r.drain(); await r.settle(); row("Optimizer Active turned on in it",s(shown(r)))
    x=shown(r)["cl"]; await x.async_turn_on(); await r.drain(); await r.settle(); row("thermostat turned on in it",s(shown(r)))
async def offon():
    """A window automation in a pause: Off, then on again by the note's rule (the mode chosen, kept)."""
    for how in ("switch.turn_on by the note: keeps the mode chosen","today's rule: Auto from Off"):
        r=await up(); await r.call("set_mode",{"mode":"economy"}); await r.settle(); await ask(r,P(r,2))
        await r.call("set_mode",{"mode":"off"}); await r.settle()
        if how.startswith("today"): await r.call("set_mode",{"mode":"auto"}); await r.settle()
        await r.cycle(30,5); row(how,"| half an hour after the end:",s(shown(r)),"holds",ledger(r))
async def gone():
    """One device away at the press: minutes from its answer until it has its value back, by the ledger as it is."""
    for e in ("number.flow","select.mode","switch.hp"):
        r=await up(price=lambda t: 3.0 if t.hour%2 else 0.3); held=ledger(r); own=r.act[e]; r.act[e]=("unavailable",own[1]); r.touch()
        await ask(r,P(r,3)); l0=ledger(r); r.writes()
        r.now+=7*M; r.act[e]=own; r.touch(); n=0
        for ids,action in list(getattr(r.hass,"state_listeners",[])): 
            if e in ids:
                from types import SimpleNamespace as NS
                action(NS(data={"entity_id":e,"old_state":FakeState("unavailable"),"new_state":r.hass.states.get(e)}))
        await r.drain(); 
        while e in ledger(r) and n<40:
            n+=1; r.now+=M; r.touch()
            if (r.now-T0).total_seconds()%1800<60: await r.c.async_refresh()
            await r.drain()
        row("away at the press",e,"held",held,"left",l0,"| minutes after its answer",n,"now",r.act[e][0])
ROWS2=[("one zone, minimum 19",{}, None),("minimum 14",{"min_temperature":14.0,"target_temperature":16.0},None),("night lower by 2",{"night_min_offset":2.0},None),("away at 12",{"away_enabled":True,"away_temperature":12.0},"away")]
async def line():
    """The lowest floor the next plan keeps in the chosen mode, beside the block's line, in and out of a pause."""
    for name,cfg,aw in ROWS2:
        for mode in ("auto","economy"):
            r=await up(cfg=cfg); await r.call("set_mode",{"mode":mode}); await r.settle()
            if aw: await r.call("set_away",{"active":True}); await r.settle()
            def low():
                c,_p,_s=r.c._solve_hubs(96); return c
            c=low(); f=r.c.comfort_floors_c(r.now)[0]
            await ask(r,P(r,3)); c2=low()
            row(name,mode,"| floor in force",f,"| block ends at",round(max(15.0,f-1.5)+.3,2),"| solve min",c.min_temp,"night offset",getattr(c,"night_min_offset",None),"| asked inside the pause",c2.min_temp)
async def crash0():
    """Control: the same death and the same time down, no pause."""
    for mode in ("comfort","boost","economy"):
        r=await up(); await r.call("set_mode",{"mode":mode}); await r.settle(); await r.cycle(30); b=ledger(r); r.writes()
        await r.restart(90); a=(ledger(r),W(r)); await r.cycle(30); a2=(ledger(r),W(r)); await r.cycle(30,2)
        row("no pause,",mode,"held",b,"| start",a,"| +30",a2,"| +90",ledger(r),{k:v[0] for k,v in r.act.items()})
go(*[globals()[n] for n in (sys.argv[1:] or ())])
