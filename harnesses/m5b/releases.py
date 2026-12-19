"""D16 M5 (hold and release): per log_held site of holdsB, enter the hold, then remove its cause
with no person acting (no restart, option change or service call by a user) and count what the
production seam does next.

Metric, per site: <site>_held = writes (set_value / set_temperature calls reaching
hass.services.async_call, or async_arm's answer, or the reading's problem) while the hold's cause
is present; <site>_released = the same count on the next pass after the cause clears by itself.
A site that releases automatically reads held=0, released>=1. A site that gates no write reads
writes>=1 while its latch is active. Count key: calls reaching the service seam, never a module's
own record.
Instrumented symbols: heat_curve:write_displace/_send/write_persistent (through
coordinator:async_publish_ecl110_command), off_restore:async_arm/_captured/_land/_restore_key,
pump_arbiter:_space_target, inputs:InputReader._age_gate, store:save_held.

Command (from the worktree root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m5b/releases.py [--perturb]
Expected at baseline (exact counts): see the RESULT block; every *_held=0 and *_released>=1, every
*_gates_no_write>=1.
Perturbation (--perturb, in memory): heat_curve.state_for's record is made sticky for the cap
(the 24 h prune disabled: deque.popleft swapped for a no-op on the arm's record) -> cap_released
goes 1 -> 0; off_restore._captured forced to None -> captured_released goes 1 -> 0; and
log_held made to return True for "space_target_flow_declared" -> space_target_released goes 1 -> 0.
Null control: the same passes with no cause ever present (null_*), which write on every pass.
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
from collections import deque  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from unittest import mock  # noqa: E402

_T0_PROC, _T0_THREAD = time.process_time(), time.thread_time()
_PRIV = tempfile.mkdtemp(prefix="d16_m5b_rel_")

sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import heat_curve, inputs, off_restore, pump_arbiter, store  # noqa: E402
from heatpump_optimizer import log_latch  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

PERTURB = "--perturb" in sys.argv
ENT = "number.curve"
OUT: dict[str, object] = {}
_seq = iter(range(10**6))


class Raising:
    def __init__(self, inner):
        self.calls, self.inner = [], inner

    async def async_call(self, domain, service, data=None, **kwargs):
        self.calls.append((domain, service, data))
        if service == "set_value":
            raise RuntimeError("device timeout")
        return await self.inner.async_call(domain, service, data, **kwargs)


def sets(hass, entity=None):
    calls = hass.services.calls if hasattr(hass, "services") else hass.calls
    return [d.get("value") for _, s, d in calls
            if s == "set_value" and (entity is None or d.get("entity_id") == entity)]


def pub(c, v):
    asyncio.run(c.async_publish_ecl110_command(v, True))


def coord(hass, **extra):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "heat_curve_displace_entity": ENT, **extra}
    return Coord(hass, FakeEntry(data=cfg, entry_id=f"m5b_rel_{next(_seq)}"))


OFF_ATTRS = {"step": 0.5, "min": -10.0, "max": 10.0}
PER_ATTRS = {"step": 0.5, "min": 5.0, "max": 35.0}


def offset_unavailable():  # heat_curve.py:396/398
    hass = FakeHass({ENT: FakeState("unavailable", unit="K", attributes=OFF_ATTRS)})
    c = coord(hass)
    pub(c, 2.0)
    held = len(sets(hass))
    hass.states.set(ENT, FakeState("0", unit="K", attributes=OFF_ATTRS))  # the device comes back
    pub(c, 2.0)
    OUT["offset_entity_held"], OUT["offset_entity_released"] = held, len(sets(hass)) - held


def offset_saturated():  # heat_curve.py:399
    attrs = {"step": 0.5, "min": -1.0, "max": 1.0}
    hass = FakeHass({ENT: FakeState("0", unit="K", attributes=attrs)})
    c = coord(hass)
    pub(c, 2.0)
    OUT["offset_saturated_gates_no_write"] = len(sets(hass))
    OUT["offset_saturated_value"] = sets(hass)[-1] if sets(hass) else None


def offset_cap():  # heat_curve.py:413
    hass = FakeHass({ENT: FakeState("0", unit="K", attributes=OFF_ATTRS)})
    c = coord(hass)
    h = heat_curve.state_for(c.entry)
    cap = heat_curve.write_cap_per_day(c.effective_config)
    now = time.monotonic()
    h.writes.extend([now - 3600.0] * cap)
    if PERTURB:
        class Sticky(deque):
            def popleft(self):  # the 24 h prune disabled
                return self[0]
        h.writes = Sticky(h.writes)
    pub(c, 2.0)
    held = len(sets(hass))
    # 24 h pass: the stamps age by a day (monotonic record shifted, the clock is not frozen)
    h.writes = type(h.writes)(s - 86400.0 for s in h.writes)
    if PERTURB:
        # the sticky record never prunes: the whole cap stays inside the window
        h.writes = type(h.writes)([now] * cap)
    try:
        pub(c, 2.0)
    except Exception:
        pass
    OUT["cap_held"], OUT["cap_released"] = held, len(sets(hass)) - held


def offset_send_fail():  # heat_curve.py:429/431
    hass = FakeHass({ENT: FakeState("0", unit="K", attributes=OFF_ATTRS)})
    c = coord(hass)
    real = hass.services
    hass.services = Raising(real)
    pub(c, 2.0)
    held = len(sets(real))
    hass.services = real  # the device answers again
    pub(c, 2.0)
    OUT["offset_send_held"], OUT["offset_send_released"] = held, len(sets(real)) - held


def persistent_unavailable():  # heat_curve.py:534
    hass = FakeHass({ENT: FakeState("unavailable", unit="°C", attributes=PER_ATTRS)})
    c = coord(hass, heat_curve_target_kind="persistent")
    pub(c, 2.0)
    held = len(sets(hass))
    hass.states.set(ENT, FakeState("22", unit="°C", attributes=PER_ATTRS))
    pub(c, 2.0)
    OUT["persistent_entity_held"], OUT["persistent_entity_released"] = held, len(sets(hass)) - held


def persistent_saturated():  # heat_curve.py:561
    attrs = {"step": 0.5, "min": 5.0, "max": 23.0}
    hass = FakeHass({ENT: FakeState("22", unit="°C", attributes=attrs)})
    c = coord(hass, heat_curve_target_kind="persistent")
    pub(c, 2.0)
    OUT["persistent_saturated_gates_no_write"] = len(sets(hass))
    OUT["persistent_saturated_value"] = sets(hass)[-1] if sets(hass) else None


def persistent_save_fails():  # store.py:968/970 through off_restore._save
    hass = FakeHass({ENT: FakeState("22", unit="°C", attributes=PER_ATTRS)})
    c = coord(hass, heat_curve_target_kind="persistent")

    async def boom(self, data):
        raise OSError("disk full")
    with mock.patch.object(store.QuarantiningStore, "async_save", boom):
        pub(c, 2.0)
    OUT["save_held_gates_no_write"] = len(sets(hass))
    OUT["save_held_latched"] = int("persist_the_off-restore_store" in
                                   {k for d in log_latch._HELD_CONDITIONS.values() for k in d})


def land_rule_r():  # off_restore.py:350 (rule R: restore of the old entity before the new is armed)
    a, b = "number.curve_a", "number.curve_b"
    hass = FakeHass({a: FakeState("22", unit="°C", attributes=PER_ATTRS),
                     b: FakeState("30", unit="°C", attributes=PER_ATTRS)})
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "heat_curve_target_kind": "persistent"}
    eid = f"m5b_rel_{next(_seq)}"
    ca = Coord(hass, FakeEntry(data={**cfg, "heat_curve_displace_entity": a}, entry_id=eid))
    pub(ca, 2.0)  # armed on a, baseline 22
    cb = Coord(hass, FakeEntry(data={**cfg, "heat_curve_displace_entity": b}, entry_id=eid))
    real = hass.services
    hass.services = Raising(real)  # the restore of a to 22 fails
    pub(cb, 2.0)
    held = len(sets(real, b))
    hass.services = real
    pub(cb, 2.0)
    OUT["land_held"], OUT["land_released"] = held, len(sets(real, b))


def captured():  # off_restore.py:311 (pump arbiter space consumer; baseline read from the entity)
    sp = "number.space_sp"
    hass = FakeHass({sp: FakeState("unavailable", unit="°C", attributes={"min": 5, "max": 30, "step": 0.5})})
    entry = FakeEntry(data={}, entry_id=f"m5b_rel_{next(_seq)}")
    cfg = {"space_setpoint_entity": sp}
    orig = off_restore._captured
    patcher = mock.patch.object(off_restore, "_captured", lambda *a, **k: (orig(*a, **k), None)[1]) \
        if PERTURB else None
    if patcher:
        patcher.start()
    try:
        held = int(asyncio.run(off_restore.async_arm(hass, entry, cfg, pump_arbiter.CONSUMER)))
        hass.states.set(sp, FakeState("21", unit="°C", attributes={"min": 5, "max": 30, "step": 0.5}))
        rel = int(asyncio.run(off_restore.async_arm(hass, entry, cfg, pump_arbiter.CONSUMER)))
    finally:
        if patcher:
            patcher.stop()
    OUT["captured_held"], OUT["captured_released"] = held, rel


def restore_key_release_fails():  # off_restore.py:411/414
    hass = FakeHass({})
    entry = FakeEntry(data={}, entry_id=f"m5b_rel_{next(_seq)}")
    key = pump_arbiter.ROW
    asyncio.run(off_restore.async_arm(hass, entry, {}, key))

    async def raising_release(*_a, **_k):
        raise RuntimeError("pump unreachable")
    with mock.patch.dict(off_restore._RELEASES, {key: raising_release}):
        asyncio.run(off_restore.async_restore(hass, entry, {}, "mode_off"))
    latched = int(f"off_restore_{key}" in log_latch._HELD_CONDITIONS.get(entry, {}))
    # back in a plan mode: the arbiter's write gate for the row is async_arm
    OUT["restore_key_latched"] = latched
    OUT["restore_key_gates_no_write"] = int(asyncio.run(off_restore.async_arm(hass, entry, {}, key)))
    n = asyncio.run(off_restore.async_restore(hass, entry, {}, "mode_off"))  # real release: no runtime -> False
    OUT["restore_key_still_armed_after_retry"] = int(key in off_restore._RECORDS[entry].armed)
    del n


def space_target():  # pump_arbiter.py:553/565
    sp = "number.room_sp"
    attrs = {"min": 16.0, "max": 30.0, "step": 0.5}
    hass = FakeHass({sp: FakeState("20", unit="°C", attributes=attrs)})
    t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
    stamps = [t0 + timedelta(minutes=15 * i) for i in range(4)]
    plan = SimpleNamespace(timestamps=stamps, optimal_setpoints=[15.0, 15.0, 21.0, 21.0])
    inp = SimpleNamespace(hass=hass, config={"space_setpoint_entity": sp}, action=None)
    patcher = None
    if PERTURB:
        orig = pump_arbiter.log_held

        def lh(owner, key, active, *a, **k):
            return orig(owner, key, True if key.startswith("space_target_flow_declared") else active, *a, **k)
        patcher = mock.patch.object(pump_arbiter, "log_held", lh)
        patcher.start()
    try:
        h = pump_arbiter._space_target(inp, plan, stamps[0] + timedelta(minutes=5), None, boosted=False)
        r = pump_arbiter._space_target(inp, plan, stamps[2] + timedelta(minutes=5), None, boosted=False)
    finally:
        if patcher:
            patcher.stop()
    OUT["space_target_held"] = int(h is not None)
    OUT["space_target_released"] = int(r is not None)
    OUT["space_target_released_value"] = r


def future_stamp():  # inputs.py:1209
    t_now = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    ahead = t_now + timedelta(minutes=10)
    hass = FakeHass({"sensor.indoor": FakeState("21.0", unit="°C", last_updated=ahead)})
    clock = {"now": t_now}
    rd = inputs.InputReader(hass, {"indoor_temp_entity": "sensor.indoor"}, now=lambda: clock["now"])
    a = rd.read("indoor_temp_entity")
    clock["now"] = ahead + timedelta(minutes=1)  # the host clock passes the stamp
    rd2 = inputs.InputReader(hass, {"indoor_temp_entity": "sensor.indoor"}, now=lambda: clock["now"])
    b = rd2.read("indoor_temp_entity")
    OUT["future_stamp_held"] = int(a.problem is None)
    OUT["future_stamp_problem"] = a.problem
    OUT["future_stamp_released"] = int(b.problem is None)


def null_controls():
    hass = FakeHass({ENT: FakeState("0", unit="K", attributes=OFF_ATTRS)})
    c = coord(hass)
    pub(c, 2.0)
    OUT["null_offset_writes"] = len(sets(hass))
    hass2 = FakeHass({ENT: FakeState("22", unit="°C", attributes=PER_ATTRS)})
    c2 = coord(hass2, heat_curve_target_kind="persistent")
    pub(c2, 2.0)
    OUT["null_persistent_writes"] = len(sets(hass2))


def main():
    for fn in (offset_unavailable, offset_saturated, offset_cap, offset_send_fail, persistent_unavailable,
               persistent_saturated, persistent_save_fails, land_rule_r, captured, restore_key_release_fails,
               space_target, future_stamp, null_controls):
        try:
            fn()
        except Exception as err:  # noqa: BLE001
            OUT[fn.__name__ + "_error"] = repr(err)
    print(f"RESULT perturbed={int(PERTURB)}")
    for k, v in OUT.items():
        print(f"RESULT {k}={v}")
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
