"""D16 M5 (hold and release): the heat-curve W3 latch ("does not hold ... not resent until the
target changes") has no automatic release while the plan's target stays the same.

Metric: number of set_value calls the heat-curve entity arm sends over N_CYCLES publishes of an
unchanged plan displace, after the W3 latch engaged, with the entity now accepting every write
(a set_value handler that makes the entity read the written value). Count key: the calls that
reach hass.services.async_call (the production seam), never the arm's own record.
Arms: offset kind (heat_curve.write_displace) and persistent kind (heat_curve.write_persistent /
_write_persistent_target), the latter also across a restart (a new coordinator on the same store).
Instrumented symbols: heatpump_optimizer.heat_curve:write_displace, :_decide,
:_write_persistent_target, driven through coordinator:HeatPumpOptimizerCoordinator.async_publish_ecl110_command.

Command (from the worktree root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m5b/w3_latch.py
Expected at baseline: offset_writes_after_latch=0, persistent_writes_after_latch=0,
  persistent_writes_after_restart=0 (exact, counts); final readings differ from the target.
Perturbation (--perturb, in memory): a time release of the latch, the one-line change
  "a latch older than RETRY_S (6 h) clears misses" applied to heat_curve._decide (offset) and
  heat_curve._write_persistent_target (persistent) by mock.patch.object. Expected: every
  *_writes_after_latch >= 1 and the final reading equals the target.
Null controls (always printed): the same arms with the plan's target changed once after the latch
  (null_offset_target_change_writes >= 1), and the arm with an entity that accepts from the start
  (null_offset_no_latch_writes == 1, no latch).
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux audit box.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from datetime import timedelta  # noqa: E402
from unittest import mock  # noqa: E402

_T0_PROC, _T0_THREAD = time.process_time(), time.thread_time()
os.environ.setdefault("TMPDIR", tempfile.gettempdir())
_PRIV = tempfile.mkdtemp(prefix="d16_m5b_w3_")

sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import heat_curve  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

PERTURB = "--perturb" in sys.argv
N_CYCLES = 48  # one day of 30-minute publishes
CYCLE_S = 1800.0
RETRY_S = 6 * 3600.0
ENT = "number.curve"


class Raising:
    """Every set_value raises (a device timeout); everything else accepted."""

    def __init__(self):
        self.calls = []

    async def async_call(self, domain, service, data=None, **kwargs):
        self.calls.append((domain, service, data))
        if service == "set_value":
            raise RuntimeError("device timeout")


def accepting(hass, unit, attrs):
    """Install a set_value handler that makes the entity read what it was told."""
    async def _set(call):
        hass.states.set(call.data["entity_id"], FakeState(str(call.data["value"]), unit=unit,
                                                          attributes=dict(attrs)))
    hass.services.async_register("number", "set_value", _set)


def sets(hass):
    return [d.get("value") for _, s, d in hass.services.calls if s == "set_value"]


def pub(coord, value):
    asyncio.run(coord.async_publish_ecl110_command(value, True))


def coord_for(hass, entry_id, **extra):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "heat_curve_displace_entity": ENT, **extra}
    return Coord(hass, FakeEntry(data=cfg, entry_id=entry_id))


# ---- perturbation: a time release of the W3 latch (in memory) ----
_orig_decide = heat_curve._decide
_orig_wpt = heat_curve._write_persistent_target


def _decide_released(held, target, reading, half_step, now):
    if now - held.written_at >= RETRY_S:
        held.misses = 0  # the one line: a latch older than RETRY_S clears
    return _orig_decide(held, target, reading, half_step, now)


async def _wpt_released(hass, entry, config, state, reading, target, seen):
    if heat_curve._age_s(state, dt_util.utcnow()) >= RETRY_S:
        state["misses"] = 0  # the same line for the persistent record
    return await _orig_wpt(hass, entry, config, state, reading, target, seen)


def offset_case(change_target_at=None, refuse=True, tag="off"):
    attrs = {"step": 0.5, "min": -10.0, "max": 10.0}
    hass = FakeHass({ENT: FakeState("0", unit="K", attributes=attrs)})
    if not refuse:
        accepting(hass, "K", attrs)
    c = coord_for(hass, f"m5b_{tag}")
    held = heat_curve.state_for(c.entry)
    # the entity does not hold 2 twice (W2 then W3): its reading stays 0
    pub(c, 2.0)
    held.written_at -= heat_curve.HELD_GRACE_S + 1
    pub(c, 2.0)
    held.written_at -= heat_curve.HELD_GRACE_S + 1
    pub(c, 2.0)
    before = len(sets(hass))
    latched = held.misses >= 2
    if refuse:
        accepting(hass, "K", attrs)  # the controller accepts writes again
    target = 2.0
    for i in range(N_CYCLES):
        if change_target_at is not None and i == change_target_at:
            target = 1.0
        held.written_at -= CYCLE_S
        held.writes = type(held.writes)(s - CYCLE_S for s in held.writes)
        pub(c, target)
    after = len(sets(hass)) - before
    return after, latched, hass.states.get(ENT).state, before


def persistent_case(change_target_at=None, tag="per"):
    attrs = {"step": 0.5, "min": 5.0, "max": 35.0}
    hass = FakeHass({ENT: FakeState("22", unit="°C", attributes=attrs)})
    real = hass.services
    c = coord_for(hass, f"m5b_{tag}", heat_curve_target_kind="persistent")

    def age(coord, seconds):
        from heatpump_optimizer import off_restore
        st = asyncio.run(off_restore.async_consumer_state(coord.hass, coord.entry, heat_curve.CONSUMER))
        if st.get("written_at"):
            st["written_at"] = (dt_util.parse_datetime(st["written_at"]) - timedelta(seconds=seconds)).isoformat()
        return st

    hass.services = Raising()  # two sends fail (a transient device timeout)
    pub(c, 2.0)
    age(c, 3601)
    pub(c, 2.0)
    raised = sum(1 for _, s, _d in hass.services.calls if s == "set_value")
    hass.services = real
    age(c, 3601)
    pub(c, 2.0)  # reads 22 = the write before: "missed", misses=1 -> latched
    st = age(c, 0)
    latched = bool(st.get("misses"))
    accepting(hass, "°C", attrs)
    before = len(sets(hass))
    target = 2.0
    for i in range(N_CYCLES):
        if change_target_at is not None and i == change_target_at:
            target = 1.0
        age(c, CYCLE_S)
        pub(c, target)
    after = len(sets(hass)) - before
    # restart: a new coordinator and entry object on the same persisted store
    c2 = coord_for(hass, f"m5b_{tag}", heat_curve_target_kind="persistent")
    before2 = len(sets(hass))
    for _ in range(N_CYCLES):
        age(c2, CYCLE_S)
        pub(c2, target)
    after2 = len(sets(hass)) - before2
    return after, after2, latched, raised, hass.states.get(ENT).state


def main():
    patches = []
    if PERTURB:
        patches = [mock.patch.object(heat_curve, "_decide", _decide_released),
                   mock.patch.object(heat_curve, "_write_persistent_target", _wpt_released)]
    for p in patches:
        p.start()
    try:
        o_after, o_latched, o_read, o_before = offset_case(tag="off" + ("p" if PERTURB else ""))
        p_after, p_restart, p_latched, p_raised, p_read = persistent_case(tag="per" + ("p" if PERTURB else ""))
        n_change, _, n_read, _ = offset_case(change_target_at=10, tag="offnull" + ("p" if PERTURB else ""))
        n_free, n_free_latched, _, n_free_before = offset_case(refuse=False, tag="offfree" + ("p" if PERTURB else ""))
        pn_after, _, _, _, pn_read = persistent_case(change_target_at=10, tag="pernull" + ("p" if PERTURB else ""))
    finally:
        for p in patches:
            p.stop()
    print(f"RESULT perturbed={int(PERTURB)}")
    print(f"RESULT offset_latched={int(o_latched)} flag")
    print(f"RESULT offset_writes_before_latch={o_before} calls")
    print(f"RESULT offset_writes_after_latch={o_after} calls")
    print(f"RESULT offset_final_reading={o_read} K (target 2)")
    print(f"RESULT persistent_failed_sends={p_raised} calls")
    print(f"RESULT persistent_latched={int(p_latched)} flag")
    print(f"RESULT persistent_writes_after_latch={p_after} calls")
    print(f"RESULT persistent_writes_after_restart={p_restart} calls")
    print(f"RESULT persistent_final_reading={p_read} degC (target 24)")
    print(f"RESULT null_offset_target_change_writes={n_change} calls (reading {n_read})")
    print(f"RESULT null_persistent_target_change_writes={pn_after} calls (reading {pn_read})")
    print(f"RESULT null_offset_no_latch_writes={n_free_before + n_free} calls latched={int(n_free_latched)}")
    proc, thr = time.process_time() - _T0_PROC, time.thread_time() - _T0_THREAD
    print(f"RESULT thread_factor={proc / thr if thr else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as fh:
            sw = next((ln.split()[1] for ln in fh if ln.startswith("pswpin")), "0")
    except OSError:
        sw = "n/a"
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
