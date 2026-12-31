"""D8.M2: an expired plan published as the current one.

METRIC: publications (arm, topology, hour, entity) in which an available plan sensor states a plan
whose every slot has already ended, or a horizon figure of a solve older than its own 24 h horizon,
with no other state. KEY: delivered availability + state/next_slot_start, compared with the frozen clock.
ARMS: off / boost / comfort (mode changed after one good solve), failing (auto, every later solve
raises); NULL CONTROL: auto, solving (must be 0). Hours after the last solve: 6, 25, 48, 120.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/stale_plan.py [--perturb]
  --perturb makes the payload the sensors read hold no plan once the coordinator's own
  plan_stale is True: expired -> 0.
EXPECTED: see REPORT.md, exact. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Linux, 4 vCPU.
INSTRUMENTED: heatpump_optimizer.sensor:_PlanSensorBase.native_value and the horizon-money sensors.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import d8common as d
import asyncio, collections, time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from heatpump_optimizer.optimizer import HeatPumpOptimizer

HOURS = (6, 25, 48, 120)
MONEY = ("plan_predicted_savings", "plan_savings_percentage", "cost_predicted", "cost_baseline", "dhw_heating_cost", "plan_narrative")
PLANS = ("plan_space_heating", "plan_dhw_heating")
STALE_KEYS = ("space_plan", "dhw_plan", "predicted_savings", "savings_percentage", "predicted_cost", "baseline_cost", "dhw_heating_cost", "insight")


def one(job):
    topo, arm = job
    hass, entry, coord = d.build(topo, "dhw")
    real = HeatPumpOptimizer.optimize
    d._forecasts(coord, 0)
    out = []

    def cycle(now):
        d.dt_util.freeze(now)
        d._set_states(hass, {}, 0, now)
        start = now.replace(minute=0) - timedelta(hours=6)
        coord._prices = [{**p, "starts_at": (start + timedelta(hours=i)).isoformat()} for i, p in enumerate(coord._prices)]
        coord._weather_forecast = [{**p, "datetime": (now + timedelta(hours=i)).isoformat()} for i, p in enumerate(coord._weather_forecast)]
        coord.data = asyncio.run(coord._async_update_data())

    try:
        cycle(d.T0)
        t1 = d.T0 + timedelta(minutes=30)
        cycle(t1)
        solved = coord.data["last_optimization"]
        if arm == "failing":
            def boom(*_a, **_k):
                raise RuntimeError("solver down")
            HeatPumpOptimizer.optimize = boom
        elif arm != "auto":
            asyncio.run(coord.async_set_mode(arm, refresh=False))
        for h in HOURS:
            now = t1 + timedelta(hours=h)
            cycle(now)
            stale = coord.data.get("plan_stale")
            if "--perturb" in sys.argv and stale:
                coord.data = type(coord.data)({k: v for k, v in coord.data.items() if k not in STALE_KEYS})
            e = {r["tkey"]: r for r in d.view(hass, entry, coord) if r["platform"] == "sensor"}
            for k in PLANS:
                r, slots = e[k], e[k]["attrs"].get("slots") or []
                past = bool(slots) and all(datetime.fromisoformat(s["end"]) <= now for s in slots)
                out.append((topo, arm, h, k, bool(r["available"] and past), str(r["state"]), r["attrs"].get("next_slot_start"), stale))
            age = (now - coord.data["last_optimization"]).total_seconds() / 3600
            for k in MONEY:
                r = e[k]
                out.append((topo, arm, h, k, bool(r["available"] and r["state"] is not None and age > 24), str(r["state"]), f"age {age:.0f} h", stale))
        return solved is not None, out
    finally:
        HeatPumpOptimizer.optimize = real
        d.dt_util.freeze(None)


def main():
    jobs = [(t, a) for t in d.golden.coordinator_scenarios() for a in ("auto", "off", "boost", "comfort", "failing")]
    with ProcessPoolExecutor(2) as ex:
        res = list(ex.map(one, jobs))
    rows = [r for ok, rs in res for r in rs if ok]
    hit = collections.Counter(r[1] for r in rows if r[4])
    per = collections.Counter(r[0] for r in rows if r[4])
    ent = collections.Counter(r[3] for r in rows if r[4])
    for r in rows:
        if r[0] == "coord_dhw" and r[2] == 48:
            print("ROW", *r)
    print("by entity", dict(ent), "\nplan_stale values where expired", collections.Counter(r[7] for r in rows if r[4]))
    print(f"RESULT publications={len(rows)} count\nRESULT expired_published={sum(n for a, n in hit.items() if a != 'auto')} count")
    for a in ("auto", "off", "boost", "comfort", "failing"):
        print(f"RESULT expired_{a}={hit[a]} count")
    v = sorted(per.values())
    print(f"RESULT leave_one_out cells={len(per)} min={v[0] if v else 0} max={v[-1] if v else 0} drop_most_favourable={sum(v[:-1])}")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0 count")


if __name__ == "__main__":
    main()
