"""D16.M3: re-solves, slow writes and held cycles against the step they were cut for.

Metric: `late_minutes`, minutes in which the supply or the mode differs from the plan in force beyond the 10-minute
        minimum run and pause (runs.MIN_RUN, MIN_PAUSE); `short_runs`, supply on or off spells under 10 minutes.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/resolve.py [--no-minimum]
Expected: late_minutes=0, short_runs=0 exact; --no-minimum (the gate holds nothing) moves short_runs up.
Hooks: heatpump_optimizer.supply_hold:hold_supply, pump_arbiter:supply_tick, :cycle_supply (driven).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from rig import *  # noqa: E402,F403
from heatpump_optimizer import supply_hold  # noqa: E402

if "--no-minimum" in sys.argv:
    supply_hold.MIN_RUN = supply_hold.MIN_PAUSE = timedelta(0)
c0, t0 = time.process_time(), time.thread_time()
X = {**ALL, "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}
late = short = cells = 0


def spells(log):
    out, start = [], 0
    for i in range(1, len(log)):
        if log[i][1][SUP] != log[i - 1][1][SUP]:
            out.append(i - start)
            start = i
    return out[1:]  # the first began before the log


# A re-solve at minute `at` replaces `old` by `new`; the supply must follow the plan in force, or be inside a minimum.
for old, new in (("partial", "idle"), ("idle", "partial"), ("dhw-only", "idle"), ("full", "dhw-only"), ("dhw-only", "partial")):
    for at in (16, 18, 20, 23, 26, 29):
        seq_old, seq_new = ["idle"] + [old] * 7, ["idle"] + [new] * 7
        r = seed_freq(Rig(seq_old, unit="flow", tank=40, phase=at, extra=X, on="off"))

        def solve(rig, m, when, at=at, seq_new=seq_new):
            if when == "before" and m == at:
                rig.set_plan(plan(seq_new))
        r.run(75, after=solve)
        bad, changed = 0, 0
        for m, s in r.log:
            if m and s[SUP] != r.log[m - 1][1][SUP]:
                changed = m
            state = (seq_new if m >= at else seq_old)[m // 15]
            on = "on" if sum(KW[state]) else "off"
            w = wanted(state, m // 15, m % 15, [0] * 8, None, "flow", "fork")
            if s[SUP] != on and m - changed >= 10:
                bad += 1
            if s[SUP] == on == "on" and not holds(w[MODE], s[MODE]):
                bad += 1
        sp = [x for x in spells(r.log) if x < 10]
        cells += 1
        late, short = late + bad, short + len(sp)
        print(f"CELL {old}->{new} at={at} late={bad} short={sp}")
# A cycle held across the end of step k: the first slot write of minute 44's cycle takes 90 s.
for before, after in (("partial", "idle"), ("dhw-only", "partial"), ("full", "min-cold-tank"), ("idle", "partial")):
    seq = ["idle", "idle", before, after, after, after]
    r = seed_freq(Rig(seq, unit="indoor", tank=40, phase=44, extra=X, on="off"))
    p = r.coord._optimization_result
    real_call = r.hass.services.async_call
    slowed = []

    async def call(domain, service, data=None, **k):
        if r.now == T0 + 44 * MIN and not slowed:
            slowed.append(1)
            r.now += timedelta(seconds=90)
            dt_util.freeze(r.now)
        return await real_call(domain, service, data, **k)
    r.hass.services.async_call = call
    r.run(75)
    bad = 0
    for m, s in r.log:
        if m >= 45:
            w = wanted(seq[m // 15], m // 15, m % 15, p.optimal_setpoints, p.valve_target_schedule[m // 15], "indoor", "fork")
            bad += sum(not holds(w.get(e), s[e]) for e in (SUP, VALVE) + ((MODE, SPACE) if s[SUP] == "on" and m > 46 else ()))
    cells += 1
    late += bad
    print(f"CELL held cycle {before}|{after} slowed={len(slowed)} late={bad}")
print(f"RESULT late_minutes={late} min\nRESULT short_runs={short} count\nRESULT cells={cells} count")
tail_results(c0, t0)
