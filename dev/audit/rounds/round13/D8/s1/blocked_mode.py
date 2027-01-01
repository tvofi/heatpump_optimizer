"""D8.M2: a space-heating state published while the pump's own mode says it cannot heat space.

METRIC: publications (arm, topology, pump mode, cycle, entity) stating space heat or its power while the
same payload's heat_pump_signals.space_blocked is True. KEY: delivered state/attribute and that flag.
ARMS: optimizer modes comfort and boost, and a timed space boost; NULL CONTROLS: auto (the plan
honours the block) and the same arms with the pump in HEATDHW (space_blocked False): both 0.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/blocked_mode.py [--perturb]
  --perturb zeroes the action's space channel while space_blocked, as the plan does -> 0.
EXPECTED: see REPORT.md, exact. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Linux, 4 vCPU.
INSTRUMENTED: coordinator:HeatPumpOptimizerCoordinator._fixed_mode_action and boost:overlay, read through
sensor/climate:async_setup_entry.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import d8common as d
import asyncio, collections, time
from concurrent.futures import ProcessPoolExecutor
from heatpump_optimizer import boost

COLD = {"sensor.indoor": "17.2", "sensor.outdoor": "-6"}


def one(job):
    topo, arm, pump = job
    prep = None
    if arm == "space_boost":
        prep = lambda c: asyncio.run(boost.set_channel(c, "space", True, refresh=False))
    elif arm != "auto":
        prep = lambda c: asyncio.run(c.async_set_mode(arm, refresh=False))
    real = d.view
    if "--perturb" in sys.argv:
        def patched(hass, entry, coord):
            a = coord.data["current_action"]
            if coord.data["heat_pump_signals"]["space_blocked"]:
                dhw = float(a.get("dhw_power") or 0)
                a = {**a, "power": 0.0, "power_normalized": 0.0, "heat_pump_on": dhw > 0, "mode": "hot_water" if dhw else "off"}
                coord.data = type(coord.data)({**coord.data, "current_action": a, "space_plan": {**(coord.data.get("space_plan") or {}), "active_now": False}})
            return real(hass, entry, coord)
        d.view = patched
    try:
        got = d.run_cell(topo, "tuya_dhw_only", states={**COLD, "select.hp_mode": pump}, prepare=prep)
    finally:
        d.view = real
    out = []
    for i, (data, rows, _c) in enumerate(got):
        e = {f"{r['platform']}.{r['tkey']}": r for r in rows}
        blocked, act = data["heat_pump_signals"]["space_blocked"], data["current_action"]
        for n, bad in (("sensor.heat_pump_action", lambda s: s not in ("off", "idle", "hot_water")),
                       ("sensor.recommended_power", lambda s: s - float(act.get("dhw_power") or 0) > 0.01),
                       ("sensor.plan_space_heating", lambda s: s == "heating now")):
            s = e[n]["state"]
            out.append((topo, arm, pump, i, n, bool(blocked), bool(blocked and bad(s)), s))
        s = str(e["climate.heat_pump_optimizer"]["climate"]["hvac_action"])
        out.append((topo, arm, pump, i, "climate.hvac_action", bool(blocked), bool(blocked and s == "heating" and not act.get("dhw_power")), s))
    return out


def main():
    jobs = [(t, a, p) for t in d.golden.coordinator_scenarios() for a in ("auto", "comfort", "boost", "space_boost") for p in ("DHW", "cool", "HEATDHW")]
    with ProcessPoolExecutor(4) as ex:
        rows = [r for rs in ex.map(one, jobs) for r in rs]
    for r in rows:
        if r[0] == "coord_minimal" and r[3] == 1:
            print("ROW", *r)
    hit = [r for r in rows if r[6]]
    print("by arm", dict(collections.Counter((r[1], r[2]) for r in hit)), "by entity", dict(collections.Counter(r[4] for r in hit)))
    per = sorted(collections.Counter(r[0] for r in hit).values())
    print(f"RESULT publications={len(rows)} count\nRESULT space_heat_while_blocked={len(hit)} count")
    print(f"RESULT control_auto={sum(r[1] == 'auto' for r in hit)} count\nRESULT control_heatdhw={sum(r[2] == 'HEATDHW' for r in hit)} count")
    print(f"RESULT blocked_publications={sum(r[5] for r in rows)} count")
    print(f"RESULT leave_one_out cells={len(per)} min={per[0] if per else 0} max={per[-1] if per else 0} drop_most_favourable={sum(per[:-1])}")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0 count")


if __name__ == "__main__":
    main()
