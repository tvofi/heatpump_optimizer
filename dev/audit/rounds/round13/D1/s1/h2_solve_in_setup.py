"""D1.M1 h2: a refresh the coordinator's constructor starts, and the cold solve it moves into `async_setup_entry`.

Metric: for a new entry (no store on disk), per config: `ctor_refreshes` = `_async_update_data` calls entered before
`__init__` returned; `solves_in_setup` = solver jobs (`optimize_in_process`) handed over before `async_setup_entry`
returned; `failed_in_setup` = refreshes that raised there; `pump_writes_in_setup` = service calls made there.
Arms: `off` (null control) scenario savings off; `on` savings on, everything else equal; `offgap`/`ongap` the same
two with one configured sensor `unavailable`, as entities are while Home Assistant starts.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1/h2_solve_in_setup.py [--perturb]
Expected (exact): off, offgap 0/0/0; on 1/1/0; ongap 1/1/1. --perturb: every arm 0/0/0.
Perturbation: `scenario_offer.schedule_backfill`'s task starts on the loop's next turn (eager_start=False) after a
yield, so its refresh follows the constructor and setup's own first refresh.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-vCPU cloud container, Linux 6.18, Python 3.14.
"""
import sys
from rig import *
from heatpump_optimizer import scenario_offer

PERTURB = "--perturb" in sys.argv
if PERTURB:
    _real = scenario_offer.async_backfill_entry
    async def _later_backfill(**k):
        await asyncio.sleep(0.05)
        return await _real(**k)
    scenario_offer.async_backfill_entry = _later_backfill

SAVINGS = {"scenario_savings_enabled": True}


async def arm(name, extra, over=None):
    storage._reset_store_disk()
    dt_util.freeze(None)
    h = Hass(states(over))
    e = Entry(data={**BASE, **extra})
    seen = {"ctor": 0, "failed": 0, "solves": 0, "in_ctor": False, "in_setup": False}
    init, update, solve = C.HeatPumpOptimizerCoordinator.__init__, C.HeatPumpOptimizerCoordinator._async_update_data, C._await_optimize

    def spy_init(self, *a, **k):
        seen["in_ctor"] = True
        try:
            return init(self, *a, **k)
        finally:
            seen["in_ctor"] = False

    async def spy_update(self):
        seen["ctor"] += seen["in_ctor"]
        try:
            return await update(self)
        except Exception as err:
            seen["failed"] += seen["in_setup"]
            print(f"  {name}: refresh failed in setup: {err}")
            raise

    async def spy_solve(*a):
        seen["solves"] += seen["in_setup"]
        return await solve(*a)

    K = C.HeatPumpOptimizerCoordinator
    K.__init__, K._async_update_data, C._await_optimize = spy_init, spy_update, spy_solve
    try:
        seen["in_setup"] = True
        t = time.monotonic()
        await H.ha_setup_entry(integration, h, e)
        wall, seen["in_setup"] = time.monotonic() - t, False
        writes = len(h.services.calls)
        await settle(h)
    finally:
        K.__init__, K._async_update_data, C._await_optimize = init, update, solve
    await H.ha_unload_entry(integration, h, e)
    await settle(h)
    print(f"RESULT {name}_ctor_refreshes={seen['ctor']} refreshes")
    print(f"RESULT {name}_solves_in_setup={seen['solves']} solves")
    print(f"RESULT {name}_failed_in_setup={seen['failed']} refreshes")
    print(f"RESULT {name}_pump_writes_in_setup={writes} writes")
    print(f"RESULT {name}_setup_wall_s={wall:.3f} s (provisional)")


async def main():
    feed()
    await arm("off", {})
    await arm("on", SAVINGS)
    await arm("offgap", {}, {"sensor.dhw": "unavailable"})
    await arm("ongap", SAVINGS, {"sensor.dhw": "unavailable"})


t0, c0, th0 = time.time(), time.process_time(), time.thread_time()
asyncio.run(main())
tail(t0, c0, th0)
