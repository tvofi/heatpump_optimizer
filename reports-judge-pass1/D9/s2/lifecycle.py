#!/usr/bin/env python3
"""D9.M1 retained_bytes outside the cycle: entry reloads, and the setup, options and repair flows.

Metric: bytes retained per repetition = tracemalloc current-bytes slope over the repetitions after --warm,
gc'd before each reading, and for reloads the number of HeatPumpOptimizerCoordinator objects still alive.
Arms: reload (integration:async_unload_entry + async_setup_entry + two cycles, options changed each time),
prefill (device_prefill:resolve_with_fallback, name_match:matches, prefill_offer:offered on the corpus),
quick (quick_setup's public functions), repairs (repairs:async_create_fix_flow, three flows init->confirm).

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/lifecycle.py --what reload --reps 40
    ... --no-reload  null control: the same cycles without the reload (learned history still fills)
    ... --hold      perturbation: the harness keeps each dropped object (a coordinator, a result), the
                    shape of a registry leak; every slope rises, live coordinators rise one per reload
Expected: REPORT.md's table. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; cloud seat, 4 vCPU Linux.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
import argparse, asyncio, gc, time, tracemalloc
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--what", choices=("reload", "prefill", "quick", "repairs"), default="reload")
ap.add_argument("--arm", default="features")
ap.add_argument("--reps", type=int, default=40)
ap.add_argument("--warm", type=int, default=10)
ap.add_argument("--no-reload", action="store_true", help="null control: the same cycles, no reload")
ap.add_argument("--hold", action="store_true")
a = ap.parse_args()
held = []


def live():
    return sum(isinstance(o, rig.cm.HeatPumpOptimizerCoordinator) for o in gc.get_objects())


async def reload_rep(r, i):
    if a.hold:
        held.append(r.coord)
    if not a.no_reload:
        await r.unload()
        r.entry.options = {**r.entry.options, "comfort_weight": 1.0 + (i % 2)}
        await r.setup()
    for _ in range(2):
        await r.cycle()


def prefill_rep(i):
    sys.path.insert(0, "tools/devices")
    import measure_prefill_corpus as m
    from heatpump_optimizer import device_prefill, name_match, prefill_offer
    out = []
    for d in m.corpus()["devices"]:
        recs = [x._replace(entity_id=f"{x.entity_id}_{i}", original_name=f"{x.original_name or ''} {i}")
                for x in m.records(d)]  # a new house every time: a cache keyed on names would grow
        res = device_prefill.resolve_with_fallback(recs)
        out.append((res, prefill_offer.qualifies(res), name_match.matches(recs, taken=res.roles),
                    prefill_offer.offered({d["name"]: recs})))
    return out


def quick_rep(i):
    from heatpump_optimizer import config_flow as cf, quick_setup as q
    cur = {"buffer_tank_volume": 300.0 + i, "dhw_enabled": bool(i % 2), "heated_area": 100 + i,
           "wood_furnace_enabled": True, "wood_tank_volume": 500.0 + i}
    ans = {q.FIELD_TWO_ZONE: True, q.FIELD_BUFFER_TANK: True, q.FIELD_DHW_TANK: True, q.FIELD_WOOD_FURNACE: True}
    return [q.proposed_answers(cur), q.stored_answers(cur), q.suggested_answers(cur), q.changed_answers(ans, cur),
            q.reanswer({**ans, "heated_area": 140 + i}, cur, cf._QUESTIONNAIRE_DEFAULTS, lambda x, y: x == y)]


async def repairs_rep(r, i):
    from heatpump_optimizer import repairs
    r.hass.config_entries.updated.clear(); r.hass.config_entries.reloaded.clear()
    r.hass.services.calls.clear(); r.hass.services.call_flags.clear()
    out = []
    for iid, data, say in (("dhw_setpoint_below_disinfection", {"entity_id": "number.dhw", "target": 52.0 + i % 5}, {}),
                           ("scenario_external_offer", {"entry_id": r.entry.entry_id}, {"offer_action": "decline"}),
                           ("combi_store_layered", {"entry_id": r.entry.entry_id}, {"combi_store": "uniform"}),
                           ("space_setpoint_unreadable", None, {})):
        f = await repairs.async_create_fix_flow(r.hass, iid, data)
        f.hass, f.issue_id, f.data = r.hass, iid, data
        out += [await f.async_step_init(None), await f.async_step_confirm(say)]
        out.append(f)
    return out


async def main():
    p0, th0 = time.process_time(), time.thread_time()
    r = None
    if a.what in ("reload", "repairs"):
        r = rig.Rig(a.arm, step_minutes=30)
        await r.setup()
        for _ in range(3 if a.what == "repairs" else 49):  # a whole day, so every slot's solve is cached
            await r.cycle()
    types = {}
    tracemalloc.start()
    xs, ys, ls, first = [], [], [], None
    for i in range(a.reps):
        if a.what == "reload":
            await reload_rep(r, i)
        else:
            out = await repairs_rep(r, i) if a.what == "repairs" else (prefill_rep if a.what == "prefill" else quick_rep)(i)
            if i == 0:
                print("# first:", str([x.get("type", "") if isinstance(x, dict) else type(x).__name__ for x in out])[:300])
            if a.hold:
                held.append(out)
            del out
        gc.collect(); gc.collect()
        if i >= a.warm:
            xs.append(i); ys.append(tracemalloc.get_traced_memory()[0])
            if a.what == "reload":
                ls.append(live())
            if first is None:
                first = tracemalloc.take_snapshot()
    P = f"RESULT {a.what}{'_hold' if a.hold else ''}{'_null' if a.no_reload else ''}_"
    print(P + f"reps={a.reps} count")
    print(P + f"retained_slope={np.polyfit(xs, ys, 1)[0]:.0f} B/rep")
    if ls:
        print(P + f"live_coordinators={ls[0]}->{ls[-1]} count"); print(P + f"errors={len(r.errors)} count")
        print(P + f"solves={r.solves} count")
    for s in tracemalloc.take_snapshot().compare_to(first, "lineno")[:12]:
        t = s.traceback[0]
        print(f"  {'/'.join(t.filename.split('/')[-2:])}:{t.lineno} {s.size_diff:+d} B {s.count_diff:+d}")
    rig.epilogue(p0, th0)

asyncio.run(main())
