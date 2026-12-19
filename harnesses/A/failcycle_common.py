"""V2 independent rig for D16-k1-1 / D16-k3-1: a stale plan under read-failing refresh cycles.

Metric (own): at T0+155 min (plan 'dd--dd--' from T0=06:00, 15-min steps, so its last step ended
T0+120 and the plan is stale, solved at T0), the number of the cycle's let-go entities
{switch.hp, number.freq, number.valve} whose state -- after every call that reached
hass.services.async_call is applied as the device would -- differs from the pre-write reading
(the 'baseline' row of D16.md: the clock past the plan's last step -> handed back), after the
FULL _async_update_data has run at T0+125/140/155, with the arbiter's own tick
(pump_arbiter.apply) and the step tick (supply_tick) run every 5 minutes in between.
Oracle: the plan's own timestamps (len 8, last index 7 -> T0+105..T0+120); past them the row is baseline.
Also reports: off_restore armed keys with _STALE True still armed at the end.
Triggers: 'update' -- _update_current_state raises RuntimeError (the _UPDATE_FAILED hold);
          'price'  -- the price entity reads 'unavailable' with no cached price (UpdateFailed, no patch);
          'ok'     -- control: same clock, the cycle's reads succeed (solve patched to keep the stale plan).
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, tempfile, logging
from datetime import timedelta
from unittest import mock
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="v2A_"), "pd"))
sys.path.insert(0, "tests")
logging.disable(logging.CRITICAL)
import plants as P  # noqa: E402
from harness import FakeEntry, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
import heatpump_optimizer.coordinator as cm  # noqa: E402
from heatpump_optimizer import off_restore, pump_arbiter  # noqa: E402

C = cm.HeatPumpOptimizerCoordinator
PROBE = ("switch.hp", "number.freq", "number.valve")
DUTIES = "dd--dd--"


def plan_end():
    plan = P._r11ar_plan(DUTIES)
    return plan.timestamps[-1] + timedelta(minutes=15)


async def scenario(trigger, eid):
    hass = P._r11ar_hass()
    hass.states.set("sensor.prices", FakeState("unavailable"))
    cfg = {**P._r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices"}
    entry = FakeEntry(data=cfg, entry_id=eid)
    c = P._r11ar_coord(hass, entry)
    await P._r11ar_drive(c, duties=DUTIES, idle=True)
    P._r11ar_settle(hass)
    pre = {e: hass.states.get(e).state for e in PROBE}
    outcomes = []
    end = plan_end()
    for m in range(125, 160, 5):
        now = P._R11AR_T0 + timedelta(minutes=m)
        dt_util.freeze(now)
        c._last_optimization = P._R11AR_T0
        assert now > end and c._plan_is_stale()
        if m in (125, 140, 155):
            with mock.patch.object(C, "async_run_optimization", lambda self: _noop()):
                if trigger == "update":
                    with mock.patch.object(C, "_update_current_state", side_effect=RuntimeError("v2 read fault")):
                        outcomes.append(await _try(c._async_update_data()))
                elif trigger == "price":
                    outcomes.append(await _try(c._async_update_data()))
                else:  # ok: the reads succeed (nothing raises before _actuate_plan)
                    with mock.patch.object(C, "_async_read_inputs", lambda self: _noop()):
                        outcomes.append(await _try(c._async_update_data()))
        # the arbiter tick and the step tick, as the one-minute timers would run them
        await pump_arbiter.apply(c)
        held = pump_arbiter.state_for(c)
        if held.wiring is not None:
            await pump_arbiter.supply_tick(held, held.wiring, now)
        P._r11ar_settle(hass)
    final = {e: hass.states.get(e).state for e in PROBE}
    base = {e: P._R11AR_BASE[e] for e in PROBE}
    miss = [e for e in PROBE if final[e] != base[e]]
    armed = off_restore.diagnostics(entry)["armed"]
    stale_armed = [k for k in armed if off_restore._STALE.get(k)]
    return dict(pre=pre, final=final, miss=miss, stale_armed=stale_armed, outcomes=outcomes)


async def _noop():
    return None


async def _try(coro):
    try:
        await coro
        return "ok"
    except Exception as err:  # noqa: BLE001
        return type(err).__name__


def run(trigger, eid):
    try:
        return asyncio.run(scenario(trigger, eid))
    finally:
        dt_util.freeze(None)


def main(tag):
    import time
    for trig in ("update", "price", "ok"):
        r = run(trig, f"{tag}_{trig}_{time.monotonic_ns()}")
        print(f"# {trig}: outcomes={r['outcomes']} pre={r['pre']} final={r['final']} stale_armed={r['stale_armed']}")
        print(f"RESULT {trig}_stale_baseline_miss={len(r['miss'])} entities {r['miss']}")
        print(f"RESULT {trig}_stale_keys_still_armed={len(r['stale_armed'])}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
