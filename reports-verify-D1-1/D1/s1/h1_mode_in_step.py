"""D1.M4 h1: a fixed mode set while the solve's experiment step is off the loop.

Metric: cells (window x mode) in which, once the cycle and every task it left have ended, the action the
coordinator commands differs from the one its own mode asks for (`_fixed_mode_action`): `stale_step` for a mode
written during `_sysid_step_off_loop`'s await, `stale_main` (null control) during the main solve's await.
`wrong_supply`: the step cells whose last power-switch write contradicts the mode's own action.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1/h1_mode_in_step.py [--perturb]
Expected: stale_main=0, stale_step=2 of 2 (exact); --perturb: stale_step=0.
Perturbation: `solve_gate.end_solve` keeps the trailing refresh it drops when a fixed mode superseded the solve.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-vCPU cloud container, Linux 6.18, Python 3.14.
"""
import sys
from rig import *

PERTURB = "--perturb" in sys.argv
SG = C.solve_gate
if PERTURB:
    def _keep(gate, mode, _end=SG.end_solve):
        trailing = gate.trailing
        _end(gate, mode)
        gate.trailing = trailing
    SG.end_solve = _keep


WINDOW_MS = {}


async def cell(window, mode):
    """Arm an experiment, run cycles to the one that steps it, write `mode` in `window`; (stale, wrong supply, minutes)."""
    t0 = datetime(2026, 3, 10, 1, 0, 5, tzinfo=timezone.utc)
    def clock(k):
        dt_util.freeze(t0 + timedelta(minutes=30 * k))
        for i, v in states({"sensor.p": "1.0"}).items():
            v.last_changed = t0 - timedelta(days=1)
            h.states.set(i, v)
    storage._reset_store_disk()
    dt_util.freeze(t0)
    h = Hass(states({"sensor.p": "1.0"}))
    e = Entry(data={**BASE, "system_identification_enabled": True, "heat_pump_power_entity": "sensor.p"})
    clock(0)
    await H.ha_setup_entry(integration, h, e)
    c = e.runtime_data
    await settle(h)
    assert await C.async_arm_sysid(c) is None, "the experiment was not armed"
    off_loop, main, hits = C._await_off_loop, C._await_optimize, []

    async def write_during(job):
        """The press lands inside the await under test: the job is handed over while its press is being served."""
        press = h.loop.create_task(c.async_set_mode(mode))
        assert await until(lambda: c._mode == mode, 5), "the press set no mode"
        hits.append(window)
        t = time.monotonic()
        out = await job
        WINDOW_MS.setdefault(window, []).append(1000 * (time.monotonic() - t))
        await press                     # the press returns to its caller before the cycle goes on
        return out

    async def spy_off(hass, fn, *a):
        job = off_loop(hass, fn, *a)
        return await (write_during(job) if window == "step" and fn.__name__ == "step_detached" and not hits else job)

    async def spy_main(hass, *a):
        job = main(hass, *a)
        return await (write_during(job) if window == "main" and not hits and k == 3 else job)

    C._await_off_loop, C._await_optimize = spy_off, spy_main
    try:
        for k in range(1, 7):
            clock(k)
            before = len(h.services.calls)
            await c.async_refresh()
            assert await settle(h)
            if hits:
                break
    finally:
        C._await_off_loop, C._await_optimize = off_loop, main
    assert hits and c._mode == mode
    want, got = c._fixed_mode_action(), c._current_action
    stale = bool(want.get("heat_pump_on")) != bool(got.get("heat_pump_on")) or want.get("mode") != got.get("mode")
    writes = [s for _d, s, _x in h.services.calls[before:] if s in ("turn_on", "turn_off")]
    wrong = bool(writes) and (writes[-1] == "turn_on") != bool(want.get("heat_pump_on"))
    pending = len([t for t in h.tasks if not t.done()])
    print(f"cell window={window} mode={mode}: commanded {got.get('mode')} {got.get('power')} kW, the mode asks "
          f"{want.get('mode')} {want.get('power')} kW, last switch write {writes[-1:]}, refreshes pending {pending}")
    clock(k + 1)
    await c.async_refresh(); await settle(h)
    healed = c._current_action.get("mode") == c._fixed_mode_action().get("mode")
    await H.ha_unload_entry(integration, h, e)
    assert not h.escaped, h.escaped
    return stale, wrong, healed


async def main():
    feed()
    out = {}
    for window in ("main", "step"):
        for mode in ("comfort", "boost"):
            out[window, mode] = await cell(window, mode)
    print(f"RESULT stale_main={sum(out['main', m][0] for m in ('comfort', 'boost'))} cells")
    print(f"RESULT stale_step={sum(out['step', m][0] for m in ('comfort', 'boost'))} cells")
    print(f"RESULT wrong_supply={sum(out['step', m][1] for m in ('comfort', 'boost'))} cells")
    print(f"RESULT step_window_ms={max(WINDOW_MS['step']):.0f} ms (provisional; main solve {max(WINDOW_MS['main']):.0f})")
    print(f"RESULT healed_only_by_next_interval={sum(out['step', m][0] and out['step', m][2] for m in ('comfort', 'boost'))} cells")


t0, c0, th0 = time.time(), time.process_time(), time.thread_time()
asyncio.run(main())
tail(t0, c0, th0)
