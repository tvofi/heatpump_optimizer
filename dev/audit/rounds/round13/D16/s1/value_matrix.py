"""D16.M2 value matrix: every plan state x space unit x mode transport x supply switch, one real arbitration pass each.
Metric: violations of the brief's state table, counted per state, read from the entities after the pass's own writes land.
Key: the entity's delivered value (mode text, set-points) against the plan arrays; no arbiter selector is called.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/value_matrix.py
Expected: see REPORT.md, exact counts. --p1, --p2 and --doc are the brief's perturbations and null control. Baseline 9b111749. Machine: 4-core Linux container.
Hooks heatpump_optimizer.pump_arbiter:apply (the real pass on a real HeatPumpOptimizerCoordinator)."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from rig import *  # noqa: F401,F403
from collections import Counter
from heatpump_optimizer import boost as B
if "--p2" in sys.argv:  # P2: a house-only step's row and code edited to allow the tank
    _m = pump_arbiter._mode_for
    pump_arbiter._mode_for = lambda inp, duty: _m(inp, None if duty == "space" else duty)
    pump_arbiter._dhw_gate_c = lambda inp: 50.0
if "--p1" in sys.argv:  # P1: the arbiter's step selection one step late
    _i = pump_arbiter.plan_step_index
    pump_arbiter.plan_step_index = lambda r, now: None if _i(r, now) is None else max(0, _i(r, now) - 1)
if "--doc" in sys.argv:  # null control: the docstring alone
    pump_arbiter.__doc__ = "edited"
c0, t0 = time.process_time(), time.thread_time()
bad, total, seen = Counter(), Counter(), []
MODES = {"tuya": (TUYA, "Heating + DHW"), "modbus": (MODBUS, "Heat + DHW"), "split": (SPLIT, "Heating")}
water = {}


def score(name, state, viol):
    total[state] += 1
    for v in viol:
        bad[(state, v)] += 1
        seen.append(f"{name}: {state} {v}")


for unit in ("indoor", "flow", "return"):
    for tr, (opts, mode) in MODES.items():
        for sw in (None, "on"):
            name = f"{unit}/{tr}/switch={sw}"
            for st in KW:
                offs = (1, 13) if st == "both" else (7,)
                for off in offs:
                    c = coordinator(st, options=opts, mode=mode, unit=unit, switch=sw, tank=20.0 if st == "min-cold-tank" else 45.0)
                    w = run(c, at(2, off)); settle(c, w)
                    score(name, st, grade(c, st, 2, w, unit=unit, offset=off))
                    if st in ("min-cold-tank", "partial", "full"):
                        water[(name, st)] = readings(c)[2]
            # sequences: heat then idle; hot water then idle; hot water then past the plan's end
            for first in ("partial", "dhw-only"):
                c = coordinator(first, options=opts, mode=mode, unit=unit, switch=sw)
                for i in (2, 3):
                    w = run(c, at(i)); settle(c, w)
                score(name, "idle-after-" + first, grade(c, "idle", 3, w, unit=unit))
                w = run(c, T0 + timedelta(hours=5)); settle(c, w)
                score(name, "baseline-after-" + first, grade(c, "baseline", None, w, unit=unit))
            # boost over partial and over idle: the top of the band
            for under in ("partial", "idle"):
                c = coordinator(under, options=opts, mode=mode, unit=unit, switch=sw)
                dt_util.freeze(at(2))
                asyncio.run(B.set_channel(c, B.CHANNEL_SPACE, True, refresh=False))
                w = run(c, at(2)); settle(c, w)
                v = grade(c, "partial", 2, w, unit=unit, boost=True)
                top = 24.0 if unit == "indoor" else 60.0
                got = readings(c)[2]
                score(name, "boost-over-" + under, v + ([f"not-band-top({got})"] if got < top and unit != "indoor" else []))
                if unit == "indoor":
                    print("boost indoor", name, under, got, "max_temp", c._ctx._opt_config.max_temp if hasattr(c, "_ctx") else "?")
            # disinfection held over partial
            c = coordinator("partial", options=opts, mode=mode, unit=unit, switch=sw)
            c._legionella.disinfect.memo = True
            w = run(c, at(2)); settle(c, w)
            m, d, s = readings(c)
            score(name, "disinfection", ["tank-refused"] * (not allowed(m)[1]) + [f"below-disinfection({d})"] * (d < 60.0))
mono = sum(not (water[(n, "min-cold-tank")] <= water[(n, "partial")] <= water[(n, "full")]) for n, s in water if s == "full")
for s in seen:
    print(s)
for st in sorted(total):
    v = sum(n for (a, _x), n in bad.items() if a == st)
    print(f"RESULT violations_{st.replace('-', '_')}={v} violations over {total[st]} cells")
print(f"RESULT water_not_monotone={mono} count")
footer(c0, t0)
