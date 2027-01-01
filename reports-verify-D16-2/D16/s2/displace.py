"""D16.M3: the ECL110 displace topic and the heat curve's offset number against the plan's displace_schedule, step by step.

Metric: minutes (after the minute's tick) in which the last payload on the /set topic, or the offset number, differs
        from the plan's displace for the covering step.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/displace.py [--p1]
Expected: wrong_topic=0 exact, wrong_number as recorded in REPORT.md; --p1 (the action cut one step late) moves both up.
Hooks: heatpump_optimizer.heat_curve:publish_ecl110_topics, :write_displace (driven by the step tail).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from rig import *  # noqa: E402,F403

if "--p1" in sys.argv:
    from heatpump_optimizer.optimizer import HeatPumpOptimizer as Opt
    real = Opt.get_current_action
    Opt.get_current_action = lambda self, result, now: real(self, result, now - 15 * MIN)
c0, t0 = time.process_time(), time.thread_time()
OFF = "number.offset"
wt = wn = n = pubs = writes = 0
rows = {}
for phase in (0, 14, 20):
    seq = tour(list(KW))
    r = Rig(seq, unit="flow", tank=40, phase=phase, extra={
        "ecl110_displace_set_topic": "ecl/set", "ecl110_displace_min": -5.0, "ecl110_displace_max": 5.0,
        "heat_curve_displace_entity": OFF, "heat_curve_target_kind": "offset"})
    r.hass.states.set(OFF, FakeState("0", unit="°C", last_updated=T0 - timedelta(hours=1), attributes={"min": -5, "max": 5, "step": 1}))
    p, last = r.coord._optimization_result, {}

    async def publish(call, last=last):
        global pubs
        pubs += 1
        last["v"] = float(call.data["payload"])
    r.hass.services.async_register("mqtt", "publish", publish)

    def look(rig, m, when, last=last, p=p):
        global wt, wn, n
        if when == "after":
            due = p.displace_schedule[m // 15]
            n += 1
            wt += last.get("v") != due
            got = float(rig.hass.states.get(OFF).state)
            if got != due:
                wn += 1
                rows[(phase, m // 15, due, got)] = rows.get((phase, m // 15, due, got), 0) + 1
    r.run(15 * len(seq) - 15, after=look)
    writes += sum(1 for _, e, _, _ in r.sent if e == OFF)
for k, v in list(rows.items())[:8]:
    print("  number", k, v)
print(f"RESULT wrong_topic={wt} min\nRESULT wrong_number={wn} min\nRESULT minutes={n} min\nRESULT publishes={pubs} count\nRESULT number_writes={writes} count")
tail_results(c0, t0)
