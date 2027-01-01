"""D1.M1 h5: a debug collection that finishes just before a reload keeps no self-tests, and nothing runs them again.

Metric: `lost` = arms whose finished collection carries `final: true` and no `self_tests` two whole setups later.
Arms: `reload` an options reload 0.05 s after `DebugCollector.finalize` (its 15 min budget covers a solver run);
`quiet` (null control) the same collection left to finish before the same reload.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1/h5_self_tests.py [--perturb]
Expected: reload_lost=1, quiet_lost=0 (exact). --perturb: reload_lost=0.
Perturbation: `async_setup_debugger` runs `_async_finish` again for a final collection that loaded without self-tests.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-vCPU cloud container, Linux 6.18, Python 3.14.
"""
import sys, tempfile
from house import *
from heatpump_optimizer import debugger

if "--perturb" in sys.argv:
    _setup = debugger.async_setup_debugger
    async def again(hass, entry, coordinator):
        await _setup(hass, entry, coordinator)
        col = debugger.collector_for(coordinator)
        if col is not None and col.final and col.self_tests is None:
            col.finalize(coordinator)
    debugger.async_setup_debugger = again


async def arm(name):
    storage._reset_store_disk()
    dt_util.freeze(datetime(2026, 3, 10, 1, 0, 5, tzinfo=timezone.utc))
    h = House(); h.config.path = lambda *a: os.path.join(tempfile.gettempdir(), "hpo-none", *a); h.config.time_zone = "UTC"
    e = Entry(data={}, options={**BASE, "debug_collect_enabled": True})
    await H.ha_setup_entry(integration, h, e); await settle(h)
    debugger.async_command(h, e, "stop")          # the user's stop; the week's end calls the same finalize
    if name == "quiet":
        await settle(h)
    else:
        await asyncio.sleep(0.05)
    for _ in range(2):
        await h._reload(e.entry_id); await settle(h)
    col = debugger.collector_for(e.runtime_data)
    lost = col.final and col.self_tests is None
    print(f"  {name}: final={col.final} rows={len(col.rows)} self_tests={None if col.self_tests is None else sorted(col.self_tests)}")
    await H.ha_unload_entry(integration, h, e); await settle(h)
    print(f"RESULT {name}_lost={int(lost)} collections")


async def main():
    feed()
    for n in ("quiet", "reload"):
        await arm(n)


t0, c0, th0 = time.time(), time.process_time(), time.thread_time()
asyncio.run(main())
tail(t0, c0, th0)
