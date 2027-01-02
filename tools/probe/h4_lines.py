"""D1.M1 h4: the d1-lifecycle lines a plain setup and unload do not reach, each driven and then torn down.

Metric: per scenario, what `leaks` finds live after the entry has ended (registrations, listeners, tasks, executor
futures, the coordinator itself), 0 expected; `h4_lines` = census call lines first driven here. Scenarios: `retry` three failed
first refreshes then a good one; `entries` migrate, update_options, remove; `reload` a reload mid-solve with a stored away override, which must be in force
after it; `fallback` an unload while the in-process fallback solves on a thread; `advisor` the same for the sensor
advisor's fallback; `stop` Home Assistant's stop event; `started` a setup before Home Assistant has started;
`recorder` the backfill's and the set-up check's recorder reads cancelled by an unload; `page` the options page's
check; `press` a button's refresh; `returned` an unavailable input reporting again; `debug` a finished collection.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1/h4_lines.py [--perturb]
Expected: every RESULT *_left=0 (exact). --perturb (`_release_registrations` drops nothing): retry_left rises.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-vCPU cloud container, Linux 6.18, Python 3.14.
"""
import signal, sys, subprocess, json, tempfile
from unittest import mock
from house import *
from homeassistant.components import recorder
from homeassistant.helpers.update_coordinator import UpdateFailed
from heatpump_optimizer import button, scenario_offer, setup_page, debugger, setup_history

if "--perturb" in sys.argv:
    C.HeatPumpOptimizerCoordinator._release_registrations = lambda self: setattr(self, "_entry_released", True)
T0 = datetime(2026, 3, 10, 1, 0, 5, tzinfo=timezone.utc)


async def up(extra=None, over=None, config=CONFIG, **attrs):
    storage._reset_store_disk(); REG.live.clear()
    dt_util.freeze(T0)
    h = House(full_states(over)); h.config.path = lambda *a: os.path.join(tempfile.gettempdir(), "hpo-none", *a); h.config.time_zone = "UTC"
    e = Entry(data={}, options={**config, **(extra or {})})
    for k, v in attrs.items():
        setattr(h, k, v)
    return h, e


async def down(h, e, refs):
    if hasattr(e, "runtime_data"):
        await H.ha_unload_entry(integration, h, e)
    await C.off_restore.async_expire(h, e)
    await settle(h, 20)
    left = [leaks(h, r) for r in refs]
    bad = sum(len(l["registrations"]) + len(l["tasks"]) + len(l["executor"]) + l["listeners"] + l["coordinator_alive"] for l in left)
    if bad or h.escaped:
        print("  LEFT", left, h.escaped)
    return bad + len(h.escaped)


async def retry():
    h, e = await up()
    refs, real, init = [], C.HeatPumpOptimizerCoordinator._fetch_tibber_prices, C.HeatPumpOptimizerCoordinator.__init__
    async def dead(self):
        await asyncio.sleep(0)
        raise UpdateFailed("no price")
    def keep(self, *a, **k):
        refs.append(weakref.ref(self)); init(self, *a, **k)
    K = C.HeatPumpOptimizerCoordinator
    K._fetch_tibber_prices, K.__init__ = dead, keep
    try:
        for _ in range(3):
            try:
                await H.ha_setup_entry(integration, h, e)
            except H.ConfigEntryNotReady:
                pass
            else:
                raise AssertionError("the setup did not fail")
        await settle(h)
        h.jobs.clear()
        err = None
        print("  retry: after three failures", [leaks(h, r)["coordinator_alive"] for r in refs], sorted(s for s, _ in REG.live.values()), h.state_listeners, h.intervals, h.bus.listeners)
        left = sum(leaks(h, r)["coordinator_alive"] for r in refs[:-1]) + len(REG.live) + len(h.state_listeners) + len(h.intervals) + len(h.bus.listeners)
        K._fetch_tibber_prices = real
        await H.ha_setup_entry(integration, h, e); await settle(h)
    finally:
        K._fetch_tibber_prices, K.__init__ = real, init
    return left + await down(h, e, refs)  # the latest failed attempt is held (`entry_tasks._LEFT`) until the next setup


async def entries():
    """migrate, update_options (a no-op save, then a change), remove inside the unload grace."""
    h, e = await up()
    e.version, e.minor_version = 1, 1
    def update(entry, options=None, data=None, **k):
        for n, v in {**k, **({} if options is None else {"options": options}), **({} if data is None else {"data": data})}.items():
            setattr(entry, n, v)
    h.config_entries.async_update_entry = update
    assert await integration.async_migrate_entry(h, e)
    await H.ha_setup_entry(integration, h, e); r = weakref.ref(e.runtime_data); await settle(h)
    first = r()
    await e.update_listeners[0](h, e)
    assert e.runtime_data is first, "a no-op save reloaded"
    e.options = {**e.options, "target_temperature": 20.5}
    await e.update_listeners[0](h, e); await settle(h)
    assert e.runtime_data is not first, "a changed option did not reload"
    r2 = weakref.ref(e.runtime_data); first = None
    await H.ha_unload_entry(integration, h, e)
    armed = [s for s, _ in REG.live.values()]
    n = len(h.writes)
    await integration.async_remove_entry(h, e)
    print(f"  entries: grace registrations at the removal {armed}, hand-back writes at it {[w[1:] for w in h.writes[n:]]}")
    return await down(h, e, [r, r2])


async def reload():
    h, e = await up()
    await H.ha_setup_entry(integration, h, e); c = e.runtime_data; await settle(h)
    await c.async_set_away(active=True, return_time=(T0 + timedelta(hours=9)).isoformat()); await settle(h)
    want = c._away_state.override_active and not c._away_state.active  # held, not yet resolved by a solve
    r = weakref.ref(c)
    task = asyncio.ensure_future(c.async_refresh())
    await until(lambda: any(a[0].__name__ == "optimize_in_process" and not f.done() for n, a, f in h.jobs if n == "_run_in_process"))
    c = None
    assert await h._reload(e.entry_id)
    await asyncio.gather(task, return_exceptions=True); task = None
    await settle(h)
    new = e.runtime_data
    print("  reload: override", want, new._away_state.active, "update", new.last_update_success, "plan", new._optimization_result is not None)
    kept = want and new._away_state.active and new.last_update_success and new._optimization_result is not None
    r2 = weakref.ref(new); new = None
    return (0 if kept else 100) + await down(h, e, [r, r2])


async def fallback(fn="optimize_in_process"):
    h, e = await up()
    def broken():
        raise OSError("cannot fork")
    if fn == "rank_sensor_advisor":  # a few ms of work, held long enough to unload under
        real = C.topology.rank_sensor_advisor
        def rank_sensor_advisor(*a):
            time.sleep(0.4)
            return real(*a)
        C.topology.rank_sensor_advisor = rank_sensor_advisor
    with mock.patch.object(C, "_ensure_worker", broken):
        await H.ha_setup_entry(integration, h, e)
        await until(lambda: any(n == fn and not f.done() for n, a, f in h.jobs))
        c = e.runtime_data; r = weakref.ref(c); c = None
        assert any(n == fn and not f.done() for n, a, f in h.jobs), "the fallback was not in flight"
        t = time.monotonic()
        await H.ha_unload_entry(integration, h, e)
        print(f"  {fn}: unload during its fallback took {time.monotonic() - t:.2f} s; still on a thread after it: "
              f"{[n for n, a, f in h.jobs if not f.done()]}")
        writes = len(h.writes)
        await until(lambda: all(f.done() for n, a, f in h.jobs))
        await settle(h)
        return len(h.writes) - writes + await down(h, e, [r])


async def stop():
    h, e = await up()
    await H.ha_setup_entry(integration, h, e); c = e.runtime_data; await settle(h)
    task = asyncio.ensure_future(c.async_refresh())
    await asyncio.sleep(0.1)
    await H.ha_stop_event(h)
    await asyncio.gather(task, return_exceptions=True)
    h.data.pop(C.solve_gate.WORKER_STOPPING, None)
    r = weakref.ref(c); c = task = None
    return await down(h, e, [r])


async def started():
    h, e = await up(is_running=False)
    await H.ha_setup_entry(integration, h, e); r = weakref.ref(e.runtime_data); await settle(h)
    return await down(h, e, [r])


async def recorded():
    h, e = await up()
    inst = recorder.install(h)
    gate = asyncio.Event()
    async def slow(target, *a):
        await gate.wait()
        return target(*a)
    inst.async_add_executor_job = lambda t, *a: (h_reg("async_add_executor_job", t), slow(t, *a))[1]
    def h_reg(call, what):
        s = REG.site(call)
        if s:
            REG.seen[s] += 1
    with mock.patch.object(scenario_offer.scenario_savings, "backfill_analytical", lambda *a: ["2026-02"]), \
            mock.patch.object(scenario_offer, "_backfill_cutoffs", lambda *a: ({}, datetime(2026, 2, 1, tzinfo=timezone.utc))):
        await H.ha_setup_entry(integration, h, e)
        r = weakref.ref(e.runtime_data)
        await asyncio.sleep(1.0)
        return await down(h, e, [r])


async def page():
    h, e = await up()
    await H.ha_setup_entry(integration, h, e); r = weakref.ref(e.runtime_data); await settle(h)
    flow = SimpleNamespace(hass=h, _entry=e, _current=dict(e.options), async_show_form=lambda **k: k, async_show_menu=lambda **k: k)
    step = setup_page.check_step((), (), lambda *a, **k: {})
    with mock.patch.object(setup_page.settings_index, "parent_of", lambda *a: None):
        step = setup_page.check_step((), (), lambda *a, **k: {})
    try:
        await step(flow)
    except Exception as err:  # the page's text is D4's; its executor job has run
        print("  page:", repr(err)[:160])
    flow = None
    return await down(h, e, [r])


async def press():
    h, e = await up()
    await H.ha_setup_entry(integration, h, e); c = e.runtime_data; await settle(h)
    found = []
    await button.async_setup_entry(h, e, lambda es, *a: found.extend(es))
    b = next(x for x in found if type(x) is button.SystemIdentificationButton)
    b.hass = h
    await b.async_press()
    r = weakref.ref(c); c = b = None; found.clear()
    return await down(h, e, [r])


async def returned():
    h, e = await up(over={"sensor.outdoor": "unavailable"})
    await H.ha_setup_entry(integration, h, e); c = e.runtime_data; await settle(h)
    h.fire("sensor.outdoor", FakeState("4.0", last_updated=dt_util.utcnow()))
    r = weakref.ref(c); c = None
    return await down(h, e, [r])


async def debug():
    h, e = await up()
    await H.ha_setup_entry(integration, h, e); c = e.runtime_data; await settle(h)
    col = debugger.collector_for(c)
    await col.async_bundle(c, {}, e)
    col.finalize(c)
    await asyncio.sleep(0.05)
    r = weakref.ref(c); c = col = None
    return await down(h, e, [r])


SCEN = {"retry": retry, "entries": entries, "reload": reload, "fallback": fallback, "advisor": lambda: fallback("rank_sensor_advisor"), "stop": stop,
        "started": started, "recorder": recorded, "page": page, "press": press, "returned": returned, "debug": debug}


if "--only" in sys.argv:
    SCEN = {k: v for k, v in SCEN.items() if k in sys.argv[sys.argv.index("--only") + 1].split(",")}


async def shard(i):
    feed()
    out = {}
    for name in list(SCEN)[i::4]:
        try:
            out[name] = await asyncio.wait_for(SCEN[name](), 60)
        except Exception as err:
            import traceback; traceback.print_exc(limit=-6, file=sys.stdout)
            out[name] = -1
    print("SHARD " + json.dumps({"out": out, "seen": [s for s in REG.seen if s]}))


if "--shard" in sys.argv:
    logging.disable(logging.CRITICAL)
    asyncio.run(shard(int(sys.argv[-1])))
else:
    t0, c0, th0 = time.time(), time.process_time(), time.thread_time()
    end_children = []
    signal.signal(signal.SIGTERM, lambda *a: ([p.kill() for p in end_children], sys.exit(1)))
    ps = end_children = [subprocess.Popen([sys.executable, __file__, *sys.argv[1:], "--shard", str(i)], stdout=subprocess.PIPE, text=True) for i in range(4)]
    out, seen = {}, set()
    for p in ps:
        for l in p.communicate()[0].splitlines():
            if l.startswith("SHARD "):
                d = json.loads(l[6:]); out.update(d["out"]); seen |= set(d["seen"])
            else:
                print(l)
    for n in SCEN:
        print(f"RESULT {n}_left={out.get(n, -1)} registrations")
    print(f"RESULT h4_lines={len(seen)} of {len(ALL)}")
    print("SEEN", json.dumps(sorted(seen)))
    tail(t0, c0, th0)
