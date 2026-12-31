"""D1.M4 h6: what an off-loop job shares with the coordinator, and which loop-side writes survive its await.

Metric: per job function the coordinator dispatches (`_await_process`), `changed` = jobs whose arguments' pickle
differs after the await although a writer ran on the loop during it (torn input), and `lost` = (job, writer) cells
whose write no longer stands once the cycle ended. `quiet_lost` (null control) = the same writers after the cycle.
Every line of `enumerate.py d1-solve-state` is a dispatcher here: `_hybrid_replay` and `step_detached`; the main
solve, the learner's replay, the room report and the advisor ride along.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1/h6_writers.py [--perturb]
Expected: every *_reached = its cells, every *_changed and *_lost = 0 (exact). --perturb (`_await_process` hands the job the live parameters, written
in place): changed rises.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-vCPU cloud container, Linux 6.18, Python 3.14.
"""
import signal, sys, subprocess, copy, json, hashlib, pickle
from house import *
from shared import reach
from heatpump_optimizer.manual_plan import build_override

T0 = datetime(2026, 3, 10, 1, 0, 5, tzinfo=timezone.utc)
JOBS = ("optimize_in_process", "step_detached", "_hybrid_replay", "replay_step", "group_identifiability_report", "rank_sensor_advisor", None)
PERTURB = "--perturb" in sys.argv


def plan():
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    return build_override(dhw_slots=[{"start": (now + timedelta(hours=1)).isoformat(), "end": (now + timedelta(hours=2)).isoformat()}],
                          space_slots=None, expires_at=(now + timedelta(hours=6)).isoformat(), now=now)


#: writer -> (the write, whether it still stands)
WRITERS = {
    "reset": (lambda c: c.async_reset_heat_loss_learners(), lambda c: c._learned.house_heat_loss_samples < 10),
    "params": (lambda c: c.async_update_thermal_params({"buffer_cooling_rate": 0.2}), lambda c: abs(C._ctx_of(c)._thermal_params.buffer_cooling_rate - 0.2) < 1e-6),
    "target": (lambda c: c.async_set_target_temperature(21.5), lambda c: abs(C._ctx_of(c)._opt_config.target_temp - 21.5) < 1e-6),
    "economy": (lambda c: c.async_set_mode("economy"), lambda c: c._mode == "economy"),
    "away": (lambda c: c.async_set_away(active=True), lambda c: c._away_state.override_active),
    "plan": (lambda c: c.async_apply_manual_plan(plan()), lambda c: c._manual_override is not None),
    "hybrid": (lambda c: c.async_set_hybrid_source(enabled=False), lambda c: C.hybrid_source.flags_of(c).enabled is False),
}


#: What the census's two dispatchers run on: the experiment on the plain house, and a hybrid source behind a valve.
#: The valve's main solve takes 25-37 s here and is not what that arm measures: it is handed one real solve's plan.
STEP = {**BASE, "heat_pump_power_entity": "sensor.p", "system_identification_enabled": True}
HYBRID = {**STEP, "hybrid_source_enabled": True, "mixing_valve_mode": "manual", "hybrid_source_capacity_kw": 6.0, "hybrid_source_hold_temp": 45.0}
PLAN = []


async def one_plan(real):
    """The plan of one real solve of the plain house, kept for the process."""
    if not PLAN:
        async def keep(*a):
            PLAN.append(await real(*a))
            return PLAN[-1]
        storage._reset_store_disk()
        C._await_optimize = keep
        h, e = House(), Entry(data={}, options=dict(STEP))
        await H.ha_setup_entry(integration, h, e); await settle(h)
        await H.ha_unload_entry(integration, h, e); await settle(h)
    async def answer(*_a):
        await asyncio.sleep(0.05)
        return copy.deepcopy(PLAN[0])
    return answer


CELLS = [(j, w) for j in JOBS for w in WRITERS
         if j not in ("group_identifiability_report", "rank_sensor_advisor") or w in ("reset", "params", "target")]
CELLS.remove(("step_detached", "hybrid"))  # no hybrid source on that house: the write has nothing to hold

def digest(a):
    return hashlib.sha1(pickle.dumps(a, 5)).hexdigest()


async def cell(job, writer):
    solve = C._await_optimize
    dt_util.freeze(T0)
    if job == "_hybrid_replay":
        C._await_optimize = await one_plan(solve)
    try:
        return await _cell(job, writer)
    finally:
        C._await_optimize = solve


async def _cell(job, writer):
    storage._reset_store_disk(); dt_util.freeze(T0)
    h = House(); e = Entry(data={}, options=dict({"step_detached": STEP, "_hybrid_replay": HYBRID}[job]) if job in ("step_detached", "_hybrid_replay") else {k: v for k, v in CONFIG.items() if k not in ("scenario_savings_enabled", "debug_collect_enabled")})
    def clock(k):
        dt_util.freeze(T0 + timedelta(minutes=30 * k)); refresh_states(h, {"select.pump_mode": "DHW+Heating", "switch.pump": "on"})
    clock(0)
    await H.ha_setup_entry(integration, h, e); c = e.runtime_data; await settle(h)
    assert await C.async_arm_sysid(c) is None
    write, stands = WRITERS[writer]
    c._learned.house_heat_loss_scale, c._learned.house_heat_loss_samples = 1.3, 20
    real, hit, names, changed, shared, pressed = C._await_process, [], Counter(), 0, 0, []

    async def spy(hass, fn, *a):
        nonlocal changed, shared
        names[fn.__name__] += 1
        if hit or fn.__name__ != job or (k < 2 and job != "step_detached"):
            return await real(hass, fn, *a)
        cr, _h1 = reach(c); jr, _h2 = reach(a)
        shared = sorted(jr[i][0] for i in jr if i in cr)
        before = digest(a)
        run = h.loop.create_task(real(hass, fn, *a))
        await asyncio.sleep(0)
        hit.append(1)
        press = h.loop.create_task(write(c))
        await asyncio.wait([press], timeout=0.3)  # a write that waits for the cycle lands after it
        pressed.append(press)
        if PERTURB:
            C._ctx_of(c)._thermal_params.dhw_windows.append("x"); [v.append(1) for i, (p, v) in jr.items() if i in cr and isinstance(v, list)]
        try:
            out = await run
        finally:
            changed += digest(a) != before
        return out

    C._await_process = spy
    try:
        for k in range(1, 7):
            clock(k); await c.async_refresh(); await settle(h)
            if job is None and k == 2:
                await write(c); await settle(h); hit.append(1)
            await asyncio.gather(*pressed)
            await settle(h)
            if hit:
                break
    finally:
        C._await_process = real
    out = {"job": job, "writer": writer, "hit": bool(hit), "lost": bool(hit) and not stands(c), "changed": changed,
           "shared": shared if isinstance(shared, list) else [], "names": dict(names), "escaped": h.escaped[:3]}
    await H.ha_unload_entry(integration, h, e); await settle(h)
    h.pool.shutdown(wait=False)
    return out


async def shard(i):
    feed()
    cells = CELLS[i::4]
    out = []
    for x in cells:
        t = time.monotonic()
        out.append(await asyncio.wait_for(cell(*x), 60))
        print(f"  {x} {time.monotonic() - t:.1f} s", file=sys.stderr)
    print("SHARD " + json.dumps(out))


if "--shard" in sys.argv:
    logging.disable(logging.CRITICAL)
    asyncio.run(shard(int(sys.argv[-1])))
else:
    t0, c0, th0 = time.time(), time.process_time(), time.thread_time()
    end_children = []
    signal.signal(signal.SIGTERM, lambda *a: ([p.kill() for p in end_children], sys.exit(1)))
    ps = end_children = [subprocess.Popen([sys.executable, __file__, *sys.argv[1:], "--shard", str(i)], stdout=subprocess.PIPE, text=True) for i in range(4)]
    cells = []
    for p in ps:
        l = [x for x in p.communicate()[0].splitlines() if x.startswith("SHARD ")]
        assert l, "a shard ended without a result"
        cells += json.loads(l[0][6:])
    for j in JOBS:
        mine = [c for c in cells if c["job"] == j]
        name = j or "quiet"
        print(f"  {name}: shared with the coordinator {mine[0]['shared'][:6]} ({len(mine[0]['shared'])})")
        print(f"RESULT {name}_reached={sum(c['hit'] for c in mine)} of {len(mine)} cells")
        print(f"RESULT {name}_changed={sum(c['changed'] for c in mine)} jobs")
        print(f"RESULT {name}_lost={sum(c['lost'] for c in mine)} writes {[c['writer'] for c in mine if c['lost']]}")
    print("  dispatched:", dict(sum((Counter(c["names"]) for c in cells), Counter())), "escaped:", [c["escaped"] for c in cells if c["escaped"]][:4])
    tail(t0, c0, th0)
