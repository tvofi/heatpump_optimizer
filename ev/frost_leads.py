"""Reviewer's probe: frost hold (default on) through 30 cold days; which lead buckets fill, and the comfort-floor margin they give."""
import asyncio, subprocess, sys
from datetime import UTC, datetime, timedelta
tree=sys.argv[1]
sha=subprocess.check_output(["git","-C",tree,"rev-parse","--short=8","HEAD"],text=True).strip()
from harness import FakeState
from plants import _t2_coord
from homeassistant.util import dt as dt_util
from heatpump_optimizer import frost_hold, pump_arbiter, supply_hold
from heatpump_optimizer.accuracy import LEAD_BUCKETS
T0=datetime(2026,1,10,0,0,tzinfo=UTC); CLOCK=[T0]
dt_util.now=lambda *a,**k: CLOCK[0]
dt_util.utcnow=lambda: CLOCK[0]
ERR={1.0:.1,3.0:.2,6.0:.3,12.0:.45,24.0:.7}   # assumed: error grows with lead
OFF={"night+afternoon off":lambda h: h<6 or 14<=h<18, "2h off a day":lambda h: 17<=h<19, "never off (null)":lambda h: False}
async def run(name, frost, meter, days=30):
    CLOCK[0]=T0
    c=_t2_coord(heat_pump_switch_entity="switch.hp",indoor_temp_entity="sensor.in",dhw_enabled=True,dhw_temp_entity="sensor.dhw",
                confidence_margins_enabled=True,frost_hold=frost)
    c.hass.states.set("switch.hp",FakeState("on",last_updated=T0-timedelta(days=1)))
    c._current_action={"power":0.0}; c._dhw_temperature=50.0
    if meter is not None:
        real=c.arbiter_inputs
        from dataclasses import replace
        c.arbiter_inputs=lambda: replace(real(),measured_power_kw=meter)
    held=pump_arbiter.state_for(c); seen=0
    for k in range(days*48):
        t=T0+timedelta(minutes=30*k); CLOCK[0]=t
        await supply_hold.cycle_pass(c.entry,held,c.arbiter_inputs(),c._pump_signals)
        c._close_fabric_interval(); c._ctx._current_state.room_temperature=21.0
        c._pending_prediction={"when":t-timedelta(minutes=30)}
        c._record_accuracy()
        for l in LEAD_BUCKETS:
            c._accuracy.note_lead_prediction(t+timedelta(hours=l),l,21.0+ERR[l]); c._dhw_accuracy.note_lead_prediction(t+timedelta(hours=l),l,50.0+ERR[l])
        off=OFF[name](t.hour)
        for m in range(0,30,10):          # the step tick's writes
            CLOCK[0]=t+timedelta(minutes=m,seconds=30)
            frost_hold.gate(held,c.arbiter_inputs,not off)
        seen+=held.frost_holding
    a=c._accuracy; dt_h=max(c._ctx._opt_config.time_step_minutes,1.0)/60; m=c._confidence_margins(round(24/dt_h)); cnt=lambda x:[x.lead_counts.get(l,0) for l in LEAD_BUCKETS]
    print(f"RESULT tree={sha} plan={name!r} frost_hold={frost} meter_kw={meter} holding_cycles={seen} room_counts={cnt(a)} tank_counts={cnt(c._dhw_accuracy)} "
          f"room_sigma24={a.sigma(24.0):.2f} trust={a.trust():.2f} margin_24h={0 if m is None else m[-1]:.2f}")
async def main():
    for n in OFF: await run(n,True,None)
    await run("night+afternoon off",True,0.02)
    await run("night+afternoon off",False,None)
asyncio.run(main())
