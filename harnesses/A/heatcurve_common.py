"""V2 independent rig for D16-k1-3 / D16-k3-4: the heat-curve displace across the plan's let-go.

Metric (own): after the FULL _async_update_data at T0+125/140/155 min (reads succeed, the solve
is a no-op so the plan solved at T0 stays stale; plan 'dd--dd--' from T0, last step ends T0+120),
with the arbiter tick and the step tick in between, the number of heat-curve channels
{number.offset, mqtt:ecl110/displace/set, mqtt:ecl110/command} whose state (every delivered call
applied as the device would) is not the neutral 0 -- over the last-step displace d in {+3, -2}.
Oracle: past the plan's timestamps the row is 'baseline' (D16.md): handed back, neutral displace.
Control: the same entities' siblings (number.freq, number.valve, stale=True keys) at baseline.
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, tempfile, logging, time
from datetime import timedelta
from unittest import mock
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="v2Ahc_"), "pd"))
sys.path.insert(0, "tests")
logging.disable(logging.CRITICAL)
import plants as P  # noqa: E402
from harness import FakeEntry  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
import heatpump_optimizer.coordinator as cm  # noqa: E402
from heatpump_optimizer import off_restore, pump_arbiter  # noqa: E402

C = cm.HeatPumpOptimizerCoordinator
HC = ("number.offset", "mqtt:ecl110/displace/set", "mqtt:ecl110/command")
SIB = ("number.freq", "number.valve")


async def _noop(*_a, **_k):
    return None


async def scenario(displace, fresh, eid):
    hass = P._r11ar_hass()
    entry = FakeEntry(data=P._r11ar_config(), entry_id=eid)
    c = P._r11ar_coord(hass, entry)
    real_cycle = P._r11ar_cycle

    async def drive():
        await P._r11ar_drive(c, duties="dd--dd--", idle=False)
        c._current_action = {"heat_pump_on": False, "displace_value": float(displace), "valve_target": 18.0}
        await real_cycle(c, 31)
        P._r11ar_settle(hass)
    await drive()
    at_drive = {e: hass.states.get(e).state for e in HC}
    for m in range(125, 160, 5):
        now = P._R11AR_T0 + timedelta(minutes=m)
        dt_util.freeze(now)
        if fresh:  # control: a plan covering now (re-based so the clock is inside it), solved just now
            c._optimization_result = P._r11ar_plan("dd--dd--", start=now - timedelta(minutes=10))
            c._last_optimization = now
        else:
            c._last_optimization = P._R11AR_T0
        assert c._plan_is_stale() is (not fresh)
        if m in (125, 140, 155):
            with mock.patch.object(C, "async_run_optimization", _noop), \
                 mock.patch.object(C, "_async_read_inputs", _noop), \
                 mock.patch.object(C, "_cut_action", lambda self, by=None: None):
                c._current_action = {"heat_pump_on": False, "displace_value": float(displace), "valve_target": 18.0}
                await c._async_update_data()
        await pump_arbiter.apply(c)
        held = pump_arbiter.state_for(c)
        if held.wiring is not None and not fresh:
            await pump_arbiter.supply_tick(held, held.wiring, now)
        P._r11ar_settle(hass)
    final = {e: hass.states.get(e).state for e in HC + SIB}
    disp = [e for e in HC if float(final[e]) != 0.0]
    sib = [e for e in SIB if final[e] != P._R11AR_BASE[e]]
    return at_drive, final, disp, sib, off_restore.diagnostics(entry)["armed"]


def run(*a):
    try:
        return asyncio.run(scenario(*a))
    finally:
        dt_util.freeze(None)


def main(tag):
    tot = 0
    for d in (3, -2):
        at, final, disp, sib, armed = run(d, False, f"{tag}_{d}_{time.monotonic_ns()}")
        tot += len(disp)
        print(f"# d={d}: at_drive={at} final={final} armed={armed}")
        print(f"RESULT letgo_displaced_d{d}={len(disp)} channels {disp}")
        print(f"RESULT letgo_siblings_not_baseline_d{d}={len(sib)} {sib}")
    print(f"RESULT letgo_displaced_total={tot} channels (of 6)")
    at, final, disp, sib, armed = run(3, True, f"{tag}_fresh_{time.monotonic_ns()}")
    print(f"# fresh control: final={final}")
    print(f"RESULT fresh_plan_channels_at_action_displace={len(disp)} of 3 (control: a fresh plan keeps its action's displace 3)")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
