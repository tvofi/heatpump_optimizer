"""D16-s1-06, -07, -71, -79. Own metrics. Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D16-1/v_lost.py
06: writer functions called directly each 30 min cycle for 24 h over a plan that alternates 3 h heating and 3 h idle; the device drops to its own value 30 min into the first heating block;
    minutes the entity differs from the wanted value, and heating minutes with the loop pump off.
07/71: cycles (30 min) and 1-min ticks with the switch unavailable for a while: ledger notes made, and minutes after its return until the wanted state is reached, guard absent/present.
79: minutes/day the loop pump runs only because of a hot-water step, over real solves."""
from vlib import *
from heatpump_optimizer import mixing_valve, pump_schedule, boost
def circ(loss,fix=False):
    c=coord(plan([2.5]*8,[0]*8),extra={"space_circulation_pump_entity":"switch.circ"},ents={"switch.circ":FakeState("off")}); cfg=c.entry.data; off=heatoff=0
    for m in range(0,1440,5):
        want=(m//180)%2==0; dt_util.freeze(T0+timedelta(minutes=m))
        if m%30==0:
            if fix and circulation.commanded(c.entry).get("switch.circ") not in(None,st(c,"switch.circ")=="on"): circulation.commanded(c.entry).clear()
            n=len(c.hass.services.calls); asyncio.run(circulation.command(c.hass,c.entry,cfg,circulation.SPACE,want,"t")); deliver(c,n)
        if loss and m==30: c.hass.states.get("switch.circ").state="off"
        bad=(st(c,"switch.circ")=="on")!=want; off+=5*bad; heatoff+=5*(bad and want)
    return off,heatoff
for a in((True,False),(False,False),(True,True)): out(f"06_circ_loss{a[0]}_fix{a[1]}_min_off_target/heating_min_without_loop",circ(*a),"min of 1440")
def valve(loss):
    v=mixing_valve.ValveTarget(epsilon_k=0.25); ent=[20.0]; off=0
    async def arm(): return True
    async def send(t): ent[0]=t
    for m in range(0,1440,30):
        want=21.5 if (m//180)%2==0 else 20.5; asyncio.run(v.command(want,arm,send))
        if loss and m==30: ent[0]=30.0
        off+=30*(abs(ent[0]-want)>.25)
    return off
out("06_valve_loss_min_off",valve(True),"min of 1440, target moving every 3 h"); out("06_valve_null",valve(False),"min")
def supply(on,gone,back,guard):
    c=coord(plan([2.5]*96 if on else [0]*96,[0]*96),switch="off" if on else "on"); cfg=c.entry.data; real=PA.switch_supply; notes=[0]; rn=duty_ledger.note_write
    def note(held,now,slot,*a,**k): notes[0]+=slot=="supply" and st(c,"switch.hp")=="unavailable"; return rn(held,now,slot,*a,**k)
    async def g(hass,entry,config,e,o,r):
        if guard and not inputs.delivers_to(hass.states.get(e)): return
        await real(hass,entry,config,e,o,r)
    was=st(c,"switch.hp"); reached=None
    async def w(o): await PA.write_supply(c,"switch.hp",o,"plan")
    with mock.patch.object(PA,"switch_supply",g), mock.patch.object(duty_ledger,"note_write",note):
        wiring=PA.SupplyWiring(c.arbiter_inputs,boost.held_for(c),w,c.tasks.run); held=PA.state_for(c)
        for m in range(0,90):
            now=T0+timedelta(minutes=m); dt_util.freeze(now)
            if m==gone: c.hass.states.get("switch.hp").state="unavailable"
            if m==back: c.hass.states.get("switch.hp").state=was
            n=len(c.hass.services.calls)
            if m%30==0: asyncio.run(w(on)); held.supply=(PA.plan_step_start(now),on)
            else: asyncio.run(PA._supply_half(held,wiring,PA.plan_step_start(now),now))
            deliver(c,n)
            if m>=back and reached is None and st(c,"switch.hp")==("on" if on else "off"): reached=m-back
    return notes[0],reached
for on in(True,False):
    for guard in(False,True): out(f"07_71_want_{'on' if on else 'off'}_guard{guard}_ledger_notes/min_to_wanted_after_return",supply(on,0,5,guard),"count,min (30 min cycle, switch back at min 5)")
from golden import SCENARIOS, make, START
from profiles import solve_inputs
for n in("winter_single_dhw","summer_dhw_only"):
    b=make(**SCENARIOS[n]); o=b["optimizer"]; r=o.optimize(inputs=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=START))
    dt=(r.timestamps[1]-r.timestamps[0]).total_seconds()/3600
    for od in(5.0,-5.0):
        x={"on":0,"fix":0,"dhwonly":0}
        for i,t in enumerate(r.timestamps):
            a=o.get_current_action(r,t); on=pump_schedule.space_pump_follows(r,a,t,dt,[(21.5,19.0)],od)[0]
            fx=pump_schedule.space_pump_follows(r,{**a,"heat_pump_on":a["heat_pump_on"] and a["mode"]!="hot_water"},t,dt,[(21.5,19.0)],od)[0]
            x["on"]+=on; x["fix"]+=fx; x["dhwonly"]+=a["mode"]=="hot_water"
        out(f"79_{n}_outdoor{od}_loop_hours_as_is/without_dhw_clause/dhw_only_steps",tuple(round(v*dt,2) for v in x.values()),f"h of {len(r.timestamps)*dt:g}; displace {max(abs(d) for d in (r.displace_schedule or [0])):.2f}")
foot()
