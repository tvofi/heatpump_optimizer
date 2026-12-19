"""V2 independent harness for D16-k3-2: a restore sent while its entity is unavailable.

Event (different from the finder's let-go / unload arms): the user switches the mode to Off while
{switch.hp, number.freq, number.valve} read 'unavailable'; they come back; two more cycles run in
Off (each runs off_restore.async_cycle(off=True), the documented retry of a failed restore).
Service layer: hass.services.async_call is wrapped so a call whose entity reads 'unavailable' is
dropped at call time and raises nothing -- Home Assistant's entity-service filter on available
entities (the package's own inputs.delivers_to docstring states the same behaviour).
Metric (own): number of the three entities whose final reading differs from the pre-write reading
(the 'off' row of D16.md: each written entity returned to its baseline once) after the two Off
cycles; plus how many of their restore keys are still armed (a retry still owed).
Null: nothing unavailable at the Off.
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, tempfile, logging, time
from datetime import timedelta
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="v2Ak32_"), "pd"))
sys.path.insert(0, "tests")
logging.disable(logging.CRITICAL)
import plants as P  # noqa: E402
from harness import FakeEntry  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import off_restore  # noqa: E402

PROBE = ("switch.hp", "number.freq", "number.valve")
KEYS = {"switch.hp": "pump_arbiter_supply", "number.freq": "compressor_frequency", "number.valve": "mixing_valve_target"}


def ha_drop(hass, dropped):
    real = hass.services.async_call

    async def call(domain, service, data=None, **kw):
        ent = (data or {}).get("entity_id")
        st = hass.states.get(ent) if isinstance(ent, str) else None
        if st is not None and st.state == "unavailable":
            dropped.append((ent, service))
            return None
        return await real(domain, service, data, **kw)
    hass.services.async_call = call


async def scenario(unavailable, eid):
    hass = P._r11ar_hass()
    entry = FakeEntry(data=P._r11ar_config(), entry_id=eid)
    c = P._r11ar_coord(hass, entry)
    await P._r11ar_drive(c, duties="dd--dd--", idle=True)
    P._r11ar_settle(hass)
    dropped = []
    ha_drop(hass, dropped)
    written = {e: hass.states.get(e).state for e in PROBE}
    saved = {}
    if unavailable:
        for e in PROBE:
            saved[e] = hass.states.get(e).state
            hass.states.get(e).state = "unavailable"
    dt_util.freeze(P._R11AR_T0 + timedelta(minutes=50))
    await c.async_set_mode("off", refresh=False)
    P._r11ar_settle(hass)
    for e, v in saved.items():
        hass.states.get(e).state = v
    for m in (65, 80):
        dt_util.freeze(P._R11AR_T0 + timedelta(minutes=m))
        await c._apply_action()
        await c._async_step_tail()
        P._r11ar_settle(hass)
    final = {e: hass.states.get(e).state for e in PROBE}
    armed = off_restore.diagnostics(entry)["armed"]
    miss = [e for e in PROBE if final[e] != P._R11AR_BASE[e]]
    owed = [e for e in PROBE if KEYS[e] in armed]
    return written, final, miss, owed, dropped


def run(*a):
    try:
        return asyncio.run(scenario(*a))
    finally:
        dt_util.freeze(None)


for unav in (True, False):
    w, f, miss, owed, dropped = run(unav, f"k32_{unav}_{time.monotonic_ns()}")
    tag = "unavailable_at_off" if unav else "null_available"
    print(f"# {tag}: written={w} final={f} dropped={dropped}")
    print(f"RESULT {tag}_off_baseline_miss={len(miss)} entities {miss}")
    print(f"RESULT {tag}_restores_still_owed={len(owed)} {owed}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
