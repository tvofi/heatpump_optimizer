"""Round-12 design prototype: unload arms through the real setup and unload, on the finder's real loop.

Run from a repo root: PYTHONPATH=tests/hastub python3 <this dir>/unload_probe.py <arm>
Each RESULT is 0 where the behaviour is right. Env CANCEL_FIRST=1 mutates the order: work is
cancelled before the armed writes are awaited (the review's point 1).
"""
import asyncio, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARM = sys.argv[1]
sys.argv[1:] = ["--quiet"]
import realloop as rl  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import circulation, off_restore, pump_arbiter, scenario_offer  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402

LANDED = []  # (seconds, entity, state) in landing order
T0 = [0.0]


def services(hass, how, secs):
    """on/off services: ``executor`` lands in a thread, ``loop`` on the loop, ``stubborn`` ignores a cancel."""
    async def handler(call):
        ents = call.data["entity_id"]
        ent = ents[0] if isinstance(ents, list) else ents
        new = "on" if call.service == "turn_on" else "off"
        wait = secs if new == "off" else 0.01

        def land():
            LANDED.append((round(time.monotonic() - T0[0], 2), ent, new))

        def job():
            time.sleep(wait)
            land()
        if how == "executor":
            await asyncio.get_running_loop().run_in_executor(None, job)
        elif how == "loop":
            await asyncio.sleep(wait)
            land()
        else:
            end = time.monotonic() + wait
            while (left := end - time.monotonic()) > 0:
                try:
                    await asyncio.sleep(left)
                except asyncio.CancelledError:
                    pass
            land()
        hass.states.set(ent, rl.FakeState(new, last_updated=dt_util.utcnow()))
    for dom in ("switch", "homeassistant"):
        for svc in ("turn_on", "turn_off"):
            hass.services.async_register(dom, svc, handler)
    real = hass.services.async_call

    async def call(domain, service, data=None, blocking=False, **kw):
        if blocking or domain not in ("switch", "homeassistant"):
            return await real(domain, service, data, blocking=blocking, **kw)
        hass.loop.create_task(real(domain, service, data, blocking=False, **kw))  # as Home Assistant: sent, not awaited
    hass.services.async_call = call


async def loaded(duty="control", **data):
    hass = rl.RealLoopHass()
    rl.seed_states(hass)
    entry = rl.RealEntry(data={**rl.DATA, "pump_duty_mode": duty, **data}, options={})
    hass.config_entries._entries = [entry] if hasattr(hass.config_entries, "_entries") else None
    hass.states.set("switch.circ", rl.FakeState("on", last_updated=dt_util.utcnow()))
    inst = await rl.setup_instance(hass, entry, 1)
    if not await rl.wait_until(lambda: rl.solved(inst), 100):
        raise SystemExit("setup never solved")
    await rl.drain(5)
    return hass, entry, inst


def mutate():
    if os.environ.get("CANCEL_FIRST"):
        from heatpump_optimizer import entry_tasks
        real = entry_tasks.EntryTasks.end

        async def end(self, landed, refresh=None):
            for t in (*self._stop, refresh):
                if t is not None:
                    t.cancel()
            await real(self, landed, refresh)
        entry_tasks.EntryTasks.end = end


async def cut(how, secs, final=True, settle=0.05):
    hass, entry, inst = await loaded()
    mutate()
    services(hass, how, secs)
    off_restore._RECORDS.pop(entry, None)
    rl.SAVE_DELAY[0] = 0.01
    T0[0] = time.monotonic()
    hass.fire_state("sensor.indoor", rl.FakeState("24.5", last_updated=dt_util.utcnow(), unit="°C"))
    await asyncio.sleep(settle)  # the off call is out
    entry.disabled_by = "user" if final else None
    await rl.unload_instance(hass, entry, inst)
    took = time.monotonic() - T0[0]
    await asyncio.sleep(max(0.3, secs + 0.3 - took))
    held = off_restore._RECORDS.get(entry)
    seq = [s for _t, e, s in LANDED if e == "switch.hp"]
    print("DETAIL", LANDED, f"unload_s={took:.2f} armed={sorted(held.armed) if held else []}")
    print(f"RESULT {ARM}_left_off={int(not seq or seq[-1] == 'off')}")
    print(f"RESULT {ARM}_cut_issued={int('off' in seq)}")


async def circ():
    hass, entry, inst = await loaded(space_circulation_pump_entity="switch.circ")
    services(hass, "executor", 0.5)
    T0[0] = time.monotonic()
    coord = entry.runtime_data
    LANDED.clear()
    circulation.commanded(entry).clear()
    hass.async_create_task(circulation.command(hass, entry, coord.effective_config, circulation.SPACE, False, "probe"))
    await asyncio.sleep(0.05)
    entry.disabled_by = "user"
    await rl.unload_instance(hass, entry, inst)
    await asyncio.sleep(0.8)
    seq = [s for _t, e, s in LANDED if e == "switch.circ"]
    print("DETAIL", LANDED)
    print(f"RESULT circ_left_off={int(not seq or seq[-1] == 'off')}")


async def endless():
    """Work that swallows every cancel: unload and the next setup both go on; the deferred row is handed back."""
    hass, entry, inst = await loaded()
    services(hass, "loop", 0.01)
    coord = entry.runtime_data
    tried = []
    go = asyncio.Event()

    async def wedge():
        while True:
            try:
                await go.wait()
                if not tried:
                    tried.append(await off_restore.async_arm(hass, entry, coord.effective_config, pump_arbiter.SUPPLY))
                await asyncio.sleep(3600)
            except asyncio.CancelledError:
                pass
    coord.tasks.spawn(wedge())
    real_shut = coord.async_shutdown

    async def shut(*a):
        t = time.monotonic()
        await real_shut(*a)
        print("DETAIL", f"shutdown_s={time.monotonic() - t:.2f}")
    coord.async_shutdown = shut
    held = off_restore._RECORDS[entry]
    held.armed[pump_arbiter.ROW] = None
    T0[0] = time.monotonic()
    await rl.unload_instance(hass, entry, inst)
    t1 = time.monotonic()
    print("WARNED", [r[2] for r in rl.CAP.records if "task(s)" in r[2] or "Setting up" in r[2]])
    deferred = sorted(held.deferred)
    entry.data = {**entry.data, "pump_duty_mode": "off"}  # the setup does not keep the row: it is written back
    try:
        await asyncio.wait_for(rl.setup_instance(hass, entry, 2), 30)
        setup = 1
    except asyncio.TimeoutError:
        setup = 0
    t2 = time.monotonic()
    go.set()
    await asyncio.sleep(0.1)
    print("DETAIL", f"unload_s={t1 - T0[0]:.2f} setup_s={t2 - t1:.2f} deferred={deferred} armed={sorted(held.armed)} old_task_arm={tried}")
    print(f"RESULT endless_setup_blocked={1 - setup}")
    print(f"RESULT endless_row_still_deferred={int(bool(held.deferred) or pump_arbiter.ROW in held.armed)}")
    print(f"RESULT endless_old_run_arms={int(tried == [True])}")
    os._exit(0)


async def offers():
    """D1-s1-05, D1-s1-06, D1-s1-74 on one unload."""
    hass, entry, inst = await loaded()
    stuck = asyncio.Event()

    async def slow(_hass):
        await stuck.wait()
    scenario_offer._external_installed = slow
    coord = entry.runtime_data
    before = len(rl.TASKS)
    args = (hass, entry) + ((coord.tasks.spawn,) if hasattr(coord, "tasks") else ())
    scenario_offer.schedule_offer_discovery(*args)
    hass.is_running = False
    scenario_offer.schedule_offer_discovery(*args)
    hass.bus.async_fire("homeassistant_started")
    mine = [r["task"] for r in rl.TASKS[before:]]
    calls = []

    async def solve(*_a):
        try:
            await asyncio.sleep(3600)
        finally:
            await asyncio.sleep(0.05)  # an executor job's unwinding
    cm._await_optimize = solve
    coord.async_add_listener(lambda: calls.append(coord._entry_released))
    refresh = asyncio.ensure_future(coord.async_refresh())
    await rl.wait_until(lambda: coord._optimizing if hasattr(coord, "_optimizing") else coord._refresh_task is not None, 5)
    await asyncio.sleep(0.5)
    calls.clear()
    real = coord.async_shutdown
    active = []

    async def shut(*a):
        await real(*a)
        active.append(int(not refresh.done()))
    coord.async_shutdown = shut
    await rl.unload_instance(hass, entry, inst)
    print(f"RESULT s1_05_offer_searches_alive={sum(t is not None and not t.done() for t in mine)} of {len(mine)}")
    print(f"RESULT s1_06_refresh_active_after_shutdown={active[0]}")
    await asyncio.sleep(0.3)
    print(f"RESULT s1_74_listener_calls_released={sum(map(bool, calls))}")
    os._exit(0)


async def ledger():
    """D1-s1-03: a ledger read slower than the unload starts a backfill for the replacement."""
    started = []
    scenario_offer.schedule_backfill = lambda **kw: started.append(kw["ledger"])
    real, gate, n = cm.load_mapping, asyncio.Event(), []

    async def slow(store, what, *a, **k):
        if what == "ledger" and not n:
            n.append(1)
            while not gate.is_set():
                try:
                    await gate.wait()
                except asyncio.CancelledError:
                    if os.environ.get("SOFT"):
                        raise
        return await real(store, what, *a, **k)
    cm.load_mapping = slow
    hass, entry, inst = await loaded()
    old = entry.runtime_data
    await rl.unload_instance(hass, entry, inst)
    await rl.setup_instance(hass, entry, 2)
    await rl.drain(5)
    started.clear()
    gate.set()
    await rl.drain(10)
    print(f"RESULT s1_03_backfills_from_old_run={sum(led is old._ledger for led in started)}")
    os._exit(0)


async def null():
    """Null control: nothing in flight. The calls, stored documents, deferral and live registrations, for a diff."""
    import json
    import homeassistant.helpers.storage as st
    for duty in ("off", "observe", "control"):
        for final in (True, False):
            for extra in ({}, {"space_circulation_pump_entity": "switch.circ"}):
                st._DISK.clear()
                rl.REGS.clear()
                hass, entry, inst = await loaded(duty=duty, **extra)
                n = len(hass.services.calls)
                entry.disabled_by = "user" if final else None
                await rl.unload_instance(hass, entry, inst)
                held = off_restore._RECORDS.get(entry)
                calls = [(d, s_, sorted((k, str(v)) for k, v in (x or {}).items())) for d, s_, x in hass.services.calls[n:]]
                docs = {k: sorted(v) if isinstance(v, dict) else str(type(v)) for k, v in sorted(st._DISK.items())}
                live = sorted({(r.kind, r.site.split(":")[0].split("/")[-1]) for r in rl.REGS if r.live})
                print("NULL", duty, final, bool(extra), json.dumps([calls, docs, sorted(held.deferred) if held else [], sorted(held.armed) if held else [], live]))


async def own_reload():
    """The one loop the unbounded wait has: the switch's own turn_off waits for this entry's unload."""
    hass, entry, inst = await loaded()

    async def off(_call):
        await rl.unload_instance(hass, entry, inst)
    hass.services.async_register("switch", "turn_off", off)
    hass.fire_state("sensor.indoor", rl.FakeState("24.5", last_updated=dt_util.utcnow(), unit="°C"))
    print(f"RESULT own_reload_waits_on_itself={int(not await rl.wait_until(lambda: inst.unload_ok, 8))}")
    held = off_restore._RECORDS.get(entry)
    print("DETAIL armed", sorted(held.armed))


async def steady():
    """D1-s3-76: a timeout and a failure in the reference days; the null arm answers."""
    hass, entry, inst = await loaded()
    coord = entry.runtime_data
    real, escaped = cm._await_off_loop, 0
    for err in (cm.ProcessWorkerTimeout("late"), RuntimeError("broken")):
        async def bad(h, fn, *a):
            if fn.__name__ == "reference_days":
                raise err
            return await real(h, fn, *a)
        cm._await_off_loop = bad
        try:
            out = await coord.async_simulate({"max_power_kw": 3.0}, limited=False, steady=True)
            print("DETAIL", {k: out[k] for k in ("error",) if k in out})
        except Exception as exc:  # noqa: BLE001
            escaped += 1
            print("DETAIL escaped", type(exc).__name__)
    cm._await_off_loop = real
    out = await coord.async_simulate({"max_power_kw": 3.0}, limited=False, steady=True)
    print(f"RESULT s3_76_escaped={escaped} of 2")
    print(f"RESULT s3_76_null_failed={int('simulated_cost' not in out)}  # {out.get('error')}")


async def failed():
    """A setup that fails after the cut-off's off call is out, then its retry: the write lands, arming works again."""
    from homeassistant.exceptions import ConfigEntryNotReady
    hass = rl.RealLoopHass()
    rl.seed_states(hass)
    entry = rl.RealEntry(data=dict(rl.DATA), options={})
    real = hass.config_entries.async_forward_entry_setups

    async def boom(_entry, _platforms):
        services(hass, "executor", 0.4)
        hass.async_create_task(pump_arbiter.switch_supply(hass, entry, entry.runtime_data.effective_config, "switch.hp", False, "probe"))
        await asyncio.sleep(0.05)
        raise ConfigEntryNotReady("probe")
    hass.config_entries.async_forward_entry_setups = boom
    try:
        await rl.setup_instance(hass, entry, 1)
    except ConfigEntryNotReady:
        pass
    old = [r for r in rl.TASKS if r["task"] is not None and not r["bg"]]
    hass.config_entries.async_forward_entry_setups = real
    t = time.monotonic()
    await rl.setup_instance(hass, entry, 2)
    held = off_restore._RECORDS[entry]
    print("DETAIL", LANDED, f"retry_s={time.monotonic() - t:.2f} armed={sorted(held.armed)} tasks_at_failure={len(old)}")
    print(f"RESULT failed_retry_cannot_arm={int(not await off_restore.async_arm(hass, entry, entry.runtime_data.effective_config, pump_arbiter.SUPPLY))}")
    print(f"RESULT failed_supply_not_armed={int(pump_arbiter.SUPPLY not in held.armed)}")


async def load_save():
    """An unload while the ledger is being read and a save waits for that read: the stored ledger survives."""
    import homeassistant.helpers.storage as st
    key = "heatpump_optimizer_test_entry_ledger"
    hass, entry, inst = await loaded()
    entry.runtime_data._operation_score = 77.0
    entry.runtime_data._schedule_ledger_save()
    await rl.drain(5)
    await rl.unload_instance(hass, entry, inst)
    before = str(st._DISK.get(key)).count("77")
    gate = asyncio.Event()
    base = type(entry_store(hass)).__mro__[1]
    under = base.async_load

    async def slow_read(self, *a, **k):
        if key in (getattr(self, "key", ""), getattr(self, "_key", ""), getattr(self, "_store_key", "")):
            await gate.wait()
        return await under(self, *a, **k)
    base.async_load = slow_read
    inst = await rl.setup_instance(hass, entry, 2)
    entry.runtime_data._schedule_ledger_save()
    asyncio.get_running_loop().call_later(1.0, gate.set)
    await rl.unload_instance(hass, entry, inst)
    await asyncio.sleep(1.2)
    print("DETAIL stored before", before, "score after", "77" in str(st._DISK.get(key)))
    print(f"RESULT load_save_ledger_lost={int(before > 0 and '77' not in str(st._DISK.get(key)))}")


def entry_store(hass):
    from heatpump_optimizer import store
    return store.QuarantiningStore(hass, 1, "probe")


async def seams():
    """D1-s1-71's other three: a boost save, a fault-log save and an arbiter pass, each begun just before the unload."""
    from heatpump_optimizer import boost, fault_log
    hass, entry, inst = await loaded()
    coord, late, done = entry.runtime_data, [], []

    def slowed(name, real):
        first = [1]

        async def go(*a, **k):
            if not first:
                return await real(*a, **k)  # the unload's own flush is not slowed
            first.clear()
            await asyncio.sleep(0.4)
            late.append((name, bool(done)))
            return await real(*a, **k)
        return go
    boost.persist = slowed("boost", boost.persist)
    fault_log._save = slowed("fault_log", fault_log._save)
    pump_arbiter.apply = slowed("arbiter", pump_arbiter.apply)
    boost._schedule_persist(coord)
    fault_log._RECORDS[entry].saved_at = None
    fault_log._request_save(fault_log._RECORDS[entry])
    old = hass.states.get("number.dhw_sp")
    hass.fire_state("number.dhw_sp", rl.FakeState("44", last_updated=dt_util.utcnow(), attributes=dict(old.attributes)))
    await asyncio.sleep(0)
    await rl.unload_instance(hass, entry, inst)
    done.append(1)
    await asyncio.sleep(1.0)
    print("DETAIL", late)
    print(f"RESULT seams_acting_after_unload={len({n for n, after in late if after})} of 3")


ARMS = {
    "seams": seams,
    "load_save": load_save,
    "steady": steady, "failed": failed,
    "null": null, "own_reload": own_reload,
    "save_held": lambda: cut("loop", 0.05, settle=0),
    "sync_switch": lambda: cut("executor", 0.5),
    "past_bound": lambda: cut("executor", 6.0),
    "stubborn": lambda: cut("stubborn", 0.5),
    "reload": lambda: cut("executor", 0.5, final=False),
    "circ": circ, "endless": endless, "offers": offers, "ledger": ledger,
}
asyncio.run(asyncio.wait_for(ARMS[ARM](), 200))
os._exit(0)
