"""D1.M1 h3: unload at every kind of await, with one user action in flight, then set up again.

Metric, summed over cells (moment x action x offset): `leaked` = registrations, tasks or executor futures of
`enumerate.py d1-lifecycle` still live once the unload and its unload grace ended; `alive` = torn-down coordinators
still reachable then (weakref after gc); `late_writes` = service calls made after `async_unload_entry` and the
entry's unload callbacks returned, other than the deferred hand-back's own; `escaped` = exceptions no one caught;
`dead_next` = next instances whose first solved cycle did not complete. `lines_seen` of the 65 call lines driven.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1/h3_unload_races.py [--perturb]
Expected: 76 cells, leaked=alive=late_writes=escaped=dead_next=0 (exact), lines_seen 51. --perturb: `HeatPumpOptimizerCoordinator._release_registrations` drops nothing: leaked rises.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-vCPU cloud container, Linux 6.18, Python 3.14.
"""
import json, signal, subprocess, sys
from house import *
from heatpump_optimizer import boost
from heatpump_optimizer.manual_plan import build_override

SHARDS = 4
MOMENTS = ("idle", "main", "off_loop", "write")
OFFSETS = (0.0, 0.004)
if "--perturb" in sys.argv:
    C.HeatPumpOptimizerCoordinator._release_registrations = lambda self: setattr(self, "_entry_released", True)


def _override():
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    slot = {"start": (now + timedelta(hours=1)).isoformat(), "end": (now + timedelta(hours=2)).isoformat()}
    return build_override(dhw_slots=[slot], space_slots=None, expires_at=(now + timedelta(hours=6)).isoformat(), now=now)


ACTIONS = {
    "none": None,
    "mode_off": lambda c: c.async_set_mode("off"), "mode_comfort": lambda c: c.async_set_mode("comfort"),
    "away": lambda c: c.async_set_away(active=True), "held": lambda c: c.async_apply_held(),
    "plan": lambda c: c.async_apply_manual_plan(_override()), "unplan": lambda c: c.async_clear_manual_plan(),
    "reset": lambda c: c.async_reset_heat_loss_learners(), "params": lambda c: c.async_update_thermal_params({"buffer_cooling_rate": 0.2}),
    "target": lambda c: c.async_set_target_temperature(21.5), "solve": lambda c: c.async_run_optimization(),
    "refresh": lambda c: c.async_request_refresh(), "simulate": lambda c: c.async_simulate({}, limited=True),
    "arm": lambda c: C.async_arm_sysid(c), "restore": lambda c: c.async_restore_learned_snapshot(),
    "hybrid": lambda c: c.async_set_hybrid_source(enabled=False), "diagnose": lambda c: c.async_diagnose_interval(),
    "publish": lambda c: c.async_publish_current_action(), "comfort_reset": lambda c: c.async_reset_comfort_weight(),
}
EVENTS = [("binary_sensor.presence", "off"), ("sensor.dhw", "49.0"), ("sensor.house_power", "9.5"), ("sensor.p", "0.0"),
          ("binary_sensor.defrost", "on"), ("binary_sensor.booster", "on"), ("sensor.fault", "E5"), ("sensor.indoor", "20.4")]


async def cell(h, e, moment, action, offset, k):
    t0 = datetime(2026, 3, 10, 1, 0, 5, tzinfo=timezone.utc) + timedelta(hours=k)
    dt_util.freeze(t0); refresh_states(h, {"select.pump_mode": "Heating+DHW", "switch.pump": "on"})
    h.escaped.clear(); h.jobs.clear()
    ok_setup = await H.ha_setup_entry(integration, h, e)
    c = e.runtime_data
    r = weakref.ref(c)
    first = await settle(h) and c.last_update_success and (c._mode in ("off", "comfort") or c._optimization_result is not None)
    if c._mode != "auto":
        await c.async_set_mode("auto"); await settle(h)
    dt_util.freeze(t0 + timedelta(minutes=30)); refresh_states(h)
    h.latency = 0.03 if moment == "write" else 0.0
    n = len(h.writes)
    task = None
    if moment != "idle":
        task = asyncio.ensure_future(c.async_refresh())
        def at():
            live = [a[0] for name, a, f in h.jobs if name == "_run_in_process" and not f.done()]
            main = [fn for fn in live if fn.__name__ == "optimize_in_process"]
            return bool(main) if moment == "main" else bool(live and not main) if moment == "off_loop" else False
        if moment == "write":
            hit = []
            call = h.services.async_call
            async def spy(*a, **kw):
                hit.append(a); return await call(*a, **kw)
            h.services.async_call = spy
            at = lambda: bool(hit)
        while not at() and not task.done():
            await asyncio.sleep(0.001)
        if moment == "write":
            h.services.async_call = call
    reached = moment == "idle" or not task.done()
    act = asyncio.ensure_future(ACTIONS[action](c)) if ACTIONS[action] else None
    await asyncio.sleep(offset)
    for eid, v in EVENTS:  # what the house reports while the unload runs
        h.loop.call_later(0.001, lambda eid=eid, v=v: h.fire(eid, FakeState(v, attributes=dict(ATTRS.get(eid, {})), last_updated=dt_util.utcnow())))
    ok = await H.ha_unload_entry(integration, h, e)
    done, h.latency = len(h.writes), 0.0
    outs = await asyncio.gather(*[t for t in (task, act) if t], return_exceptions=True)
    await settle(h, 20)
    grace = [s for s, _ in REG.live.values() if s and "off_restore.py:726" in s]
    late = [w[1:] for w in h.writes[done:]]
    raised = [repr(o) for o in outs if isinstance(o, Exception)]
    await C.off_restore.async_expire(h, e)  # the grace's end
    await settle(h, 20)
    c = act = task = outs = None
    left = leaks(h, r)
    leaked = left["registrations"] + left["tasks"] + left["executor"]
    return {"cell": [moment, action, offset], "reached": reached, "ok": ok and ok_setup, "first": bool(first), "leaked": leaked,
            "listeners": left["listeners"], "alive": left["coordinator_alive"], "referrers": left["referrers"], "late": late,
            "escaped": list(h.escaped), "raised": raised, "grace": len(grace)}


async def shard(i):
    feed()
    cells = [(m, a, o) for i_, m in enumerate(MOMENTS) for j, a in enumerate(ACTIONS) for o in OFFSETS[(i_ + j) % 2:][:1]][i::SHARDS]
    dt_util.freeze(datetime(2026, 3, 10, 1, 0, 5, tzinfo=timezone.utc))
    out = []
    for k, (m, a, o) in enumerate(cells):
        h, e = House(), Entry(data={}, options=CONFIG)
        if not k % 2:
            storage._reset_store_disk()   # alternately a new install and one with every store on disk
        REG.live.clear()
        out.append(await cell(h, e, m, a, o, k % 20))
        h.pool.shutdown(wait=False)
    print("SHARD " + json.dumps({"cells": out, "seen": dict((s, n) for s, n in REG.seen.items() if s)}))


if "--shard" in sys.argv:
    logging.disable(logging.CRITICAL)
    asyncio.run(shard(int(sys.argv[sys.argv.index("--shard") + 1])))
else:
    t0, c0, th0 = time.time(), time.process_time(), time.thread_time()
    extra = [a for a in sys.argv[1:]]
    end_children = []
    signal.signal(signal.SIGTERM, lambda *a: ([p.kill() for p in end_children], sys.exit(1)))
    procs = end_children = [subprocess.Popen([sys.executable, __file__, *extra, "--shard", str(i)], stdout=subprocess.PIPE, text=True) for i in range(SHARDS)]
    cells, seen = [], Counter()
    for p in procs:
        line = [l for l in p.communicate()[0].splitlines() if l.startswith("SHARD ")]
        assert line, f"a shard ended without a result, rc {p.returncode}"
        doc = json.loads(line[0][6:]); cells += doc["cells"]; seen.update(doc["seen"])
    for c in cells:
        if c["leaked"] or c["alive"] or c["late"] or c["escaped"] or c["raised"] or not c["ok"] or not c["first"] or c["listeners"]:
            print("CELL", json.dumps(c)[:900])
    for l in [a for a in ALL if a not in seen]:
        print("NOT SEEN", l)
    print(f"RESULT cells={len(cells)} cells")
    print(f"RESULT reached={sum(c['reached'] for c in cells)} cells")
    print(f"RESULT leaked={sum(len(c['leaked']) + c['listeners'] for c in cells)} registrations")
    print(f"RESULT alive={sum(c['alive'] for c in cells)} coordinators")
    print(f"RESULT late_writes={sum(len(c['late']) for c in cells)} writes")
    print(f"RESULT escaped={sum(len(c['escaped']) for c in cells)} exceptions")
    print(f"RESULT dead_next={sum(not c['first'] for c in cells)} instances")
    print(f"RESULT lines_seen={len([a for a in ALL if a in seen])} of {len(ALL)}")
    tail(t0, c0, th0)
