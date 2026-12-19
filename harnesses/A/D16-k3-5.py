"""V2 independent harness for D16-k3-5: the disinfection release's OFF is re-sent between observes.

Route (different from the finder's cycle/tick/cycle mix): after the integration has turned the
disinfection switch on (it owns it), one cycle observe (reading 'on'), then the follower
(LegionellaGuard.follower.async_follow, what both the cycle's step tail and the step tick run)
called N times with the boost not commanded and NO observe in between, then one more observe and
follow. The switch device follows each write at once (plants._r11ar_hass).
Metric (own): turn_off calls to switch.dis that reached hass.services.async_call, for N = 1, 2, 3
follows between the two observes; owed: exactly 1 whatever N (one release, read back off).
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, tempfile, logging, time
from datetime import timedelta
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="v2Ak35_"), "pd"))
sys.path.insert(0, "tests")
logging.disable(logging.CRITICAL)
import plants as P  # noqa: E402
from harness import FakeEntry  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402


async def scenario(n, eid):
    hass = P._r11ar_hass()
    entry = FakeEntry(data=P._r11ar_config(), entry_id=eid)
    c = P._r11ar_coord(hass, entry)
    await P._r11ar_drive(c, duties="dd--dd--", idle=True, disinfect=True)
    P._r11ar_settle(hass)
    assert hass.states.get("switch.dis").state == "on" and "switch.dis" in c._legionella.disinfect.owned
    # the boost is not commanded from here on: a plan with no disinfection, the boost window closed
    c._legionella.disinfect.end_boost()
    hass.services.calls.clear()
    offs = []
    reader = P._r11ar_Reader(hass, dict(entry.data))
    dt_util.freeze(P._R11AR_T0 + timedelta(minutes=46))
    await c._legionella.async_observe(None, reader)
    for i in range(n):
        dt_util.freeze(P._R11AR_T0 + timedelta(minutes=46 + 15 * i))
        await c._legionella.follower.async_follow()
    dt_util.freeze(P._R11AR_T0 + timedelta(minutes=46 + 15 * n))
    await c._legionella.async_observe(None, reader)
    await c._legionella.follower.async_follow()
    offs = [s for _d, s, d in hass.services.calls if (d or {}).get("entity_id") == "switch.dis" and s == "turn_off"]
    return len(offs), hass.states.get("switch.dis").state, list(c._legionella.disinfect.owned)


def run(*a):
    try:
        return asyncio.run(scenario(*a))
    finally:
        dt_util.freeze(None)


for n in (1, 2, 3):
    k, st, owned = run(n, f"k35_{n}_{time.monotonic_ns()}")
    print(f"# N={n}: final switch.dis={st} owned_after={owned}")
    print(f"RESULT turn_off_calls_N{n}={k} (owed 1)")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
