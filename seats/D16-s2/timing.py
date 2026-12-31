"""D16.M3: every ordered pair of plan states, each written in its own step, on every write surface.

Metric: entity-minutes, sampled after each minute's tick, in which an entity does not hold what the plan's arrays
        book for the step covering that minute (rig.wanted).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/timing.py [--p1] [--default-legs] [flow|return|indoor ...]
Expected: every surface 0 but the frequency entity (316 per unit, D16-s2-01), exact; --p1 (the arbiter's step selection one step late) moves it up.
        The minimum mode legs are 0 here: at their defaults a both step's heating leg between two hot-water runs is
        served whole as hot water by rule (duty_legs R2, which the plan prices); --default-legs shows those minutes.
Hooks: heatpump_optimizer.pump_arbiter:supply_tick, :apply, coordinator:_async_step_tail (driven).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from rig import *  # noqa: E402,F403

P1 = "--p1" in sys.argv
if P1:
    real = arb.plan_step_index
    arb.plan_step_index = lambda result, now: real(result, now - 15 * MIN)
c0, t0 = time.process_time(), time.thread_time()
SEQ = tour(list(KW))
total = driven = minutes = 0
by = {}
LEGS = {} if "--default-legs" in sys.argv else {"mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}
ONLY = [a for a in sys.argv[1:] if not a.startswith("-")]
for unit in ONLY or ("flow", "return", "indoor"):
    for transport in ("fork", "gchv"):
        for phase, offset in ((0, 0), (20, 37), (14, 0)):
            r = seed_freq(Rig(SEQ, unit=unit, transport=transport, tank=40, phase=phase, extra={**ALL, **LEGS}))
            p = r.coord._optimization_result
            r.run(15 * len(SEQ) - 15, offset=offset)
            bad = 0
            for m, s in r.log:
                k = m // 15
                gate_fix = 0.0
                for e, w in wanted(SEQ[k], k, m % 15 + offset / 60, p.optimal_setpoints, p.valve_target_schedule[k], unit, transport).items():
                    driven += 1
                    got = s[e]
                    if not holds(w, got):
                        bad += 1
                        key = (unit, transport, phase, e, SEQ[k - 1] if k else "-", SEQ[k], w, got)
                        by.setdefault(key, []).append(m % 15)
            minutes += len(r.log)
            total += bad
            print(f"CELL unit={unit} transport={transport} phase={phase} offset={offset} pairs={len(SEQ) - 1} wrong={bad}")
for e in (SUP, MODE, DHW, SPACE, VALVE, FREQ, CIRC):
    rows = {k: v for k, v in by.items() if k[3] == e}
    for k, v in sorted(rows.items(), key=lambda kv: -len(kv[1]))[:4]:
        print("  WRONG", k, "minutes-in-step", v)
    print(f"RESULT wrong_{e.replace('.', '_')}={sum(map(len, rows.values()))} entity-minutes")
print(f"RESULT wrong_minutes={total} entity-minutes")
print(f"RESULT readings={driven} count")
print(f"RESULT plan_minutes={minutes} min")
tail_results(c0, t0)
