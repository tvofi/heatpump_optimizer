# a1's sibling probe for D16-k1-3: does the space set-point (pump_arbiter CONSUMER, registered without stale=True)
# get handed back on the plan let-go, like freq/valve? Same rig and clock as b_stale_displace.py.
import os, sys, asyncio, json, logging
from datetime import timedelta
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round12/D16"))
import b_rig as R
from heatpump_optimizer import off_restore, pump_arbiter
logging.disable(logging.CRITICAL)
if "--stale" in sys.argv:
    off_restore._STALE[pump_arbiter.CONSUMER] = True
AT = R.T0 + timedelta(minutes=31); PAST = R.T0 + timedelta(minutes=150)
async def arm(space, fresh):
    hass = R.make_hass(); cfg = R.config()
    entry = R.FakeEntry(data=cfg, entry_id=f"a1_{next(R.IDS)}")
    c = R.coord(hass, entry, freq=lambda *_a, **_k: 45.0); c._mode = R.MODE_AUTO
    c._optimization_result = R.plan([space]*8, [0.0]*8, [0.0]*8, [20.0]*8, [21.5]*8)
    last = {}
    def upd(calls):
        for _d, s, d in calls:
            if s == "set_value": last[R.key(d)] = float(d["value"])
            if s == "select_option": last[R.key(d)] = d["option"]
            if s in ("turn_on","turn_off"): last[R.key(d)] = s
    await R.cycle(c, AT); upd(R.settle(hass)); before = dict(last)
    for m in (0, 15):
        await R.cycle(c, PAST + timedelta(minutes=m), fresh=fresh); calls = R.settle(hass); print("CALLS", [(s, R.key(d), d.get("value", d.get("option"))) for _d, s, d in calls]); upd(calls)
    return before, last
async def main():
    for space in (3.0, 1.5):
        b, l = await arm(space, False)
        print(f"letgo space={space}: during plan {b.get('number.water_set')} after letgo {l.get('number.water_set')} (baseline 45) full={l}")
        print(f"RESULT space_setpoint_not_baseline_{space}={int(l.get('number.water_set', 45.0) != 45.0)}")
asyncio.run(main())
