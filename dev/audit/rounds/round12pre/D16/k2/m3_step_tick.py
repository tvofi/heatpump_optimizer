# D16 M3 "Timing and order": the step tick at the boundary into step k from step k-1.
#
# Metric (one line): count of oracle checks failed by what reached hass.services.async_call inside
#   step k = [timestamps[k], timestamps[k+1]) after a cycle cut in step k-1 and only the package's own
#   minute timers firing across the boundary (cell (a), owner ref 3478, is the idle->partial row,
#   swept over five cycle phases).
# Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_step_tick.py [--perturb p1]
# Expected: unperturbed RESULT a_violations=0 count, RESULT matrix_violations=1 count (the partial->both
#           row: the both step's hot-water leg never served after a heating leg, see m3_both_legs.py);
#           --perturb p1 (pump_arbiter.plan_step_index returns i-1): a_violations=5, matrix_violations=37;
#           RESULT a_oracle_k=2 index in both readings. Also: hold_dhw_leg_heating_lands_s=140 s (minimum
#           hot-water leg, by design), both_both_heating_s_in_k=0 s (R2 sandwich merge, by design),
#           both_idle_dhw_s_in_k=600 s and both_idle_heating_s_in_k=295 s (R1 lengthened hot-water leg first).
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: any (counts only, contention-immune).
# Count key: the readings the switch, mode select, indoor and hot-water set-point entities hold, replayed
#   from the (domain, service, data) calls that reached hass.services.async_call, graded against plain
#   index k of the harness's own plan arrays and the D16 state table (Tuya select offering Heating and
#   DHW (Hot Water)). Instrumented symbols: pump_arbiter.supply_tick / _step_writes / _supply_half,
#   pump_arbiter.apply (the arbitration tick), coordinator._apply_action / _write_supply.
# Oracle: k is fixed by the harness (2); the expected readings come from plan[k] by plain indexing and
#   from the D16 table; nothing from pump_arbiter is called to choose them.
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import contextlib
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m3_rig import (DHW_CONF_C, STEP, T0, TUYA, Install, fmt, footer, p1_patch, plan,  # noqa: E402
                    reading_at, run, setpoints_for, timeline, timedelta)

K = 2
N = 8
MODE_ROW = {"partial": "Heating", "full": "Heating", "dhw": "DHW (Hot Water)"}


def states_for(prev: str, cur: str, nxt: str | None = None) -> list[str]:
    # step k-2, k-1: prev; k: cur; k+1: cur (the run, where there is one, continues across the end of
    # step k), except a both step, followed by idle: a both step between hot-water legs is served whole
    # hot water by the minimum-leg rule duty_legs._with_minimums R2, a documented merge (see --both-both).
    if nxt is None:
        nxt = "idle" if cur == "both" else cur
    return [prev, prev, cur, nxt] + ["idle"] * (N - 4)


async def one(prev: str, cur: str, phase_s: int, verbose: bool, nxt: str | None = None):
    states = states_for(prev, cur, nxt)
    sp = setpoints_for(N)
    result = plan(states, setpoints=sp)
    # ORACLE: plain indexing of the harness's own arrays at k.
    t_k = result.timestamps[K]
    t_k1 = result.timestamps[K + 1]
    sp_k = result.optimal_setpoints[K]
    space_k, water_k = result.power_schedule[K], result.dhw_power_schedule[K]
    runs_k = space_k > 0 or water_k > 0
    ins = Install(options=TUYA, mode_state="Heating + DHW", room_set=17.0)
    ins.arm_capture()
    try:
        t_cycle = result.timestamps[K - 1] + timedelta(seconds=phase_s)
        await ins.cycle(t_cycle, result)
        await ins.run_until(t_cycle, t_k1 + timedelta(minutes=2))
    finally:
        ins.disarm()
    sw = timeline(ins, "switch.hp", "off")
    md = timeline(ins, "select.pump_mode", "Heating + DHW")
    rs = timeline(ins, "number.room_set", 17.0)
    dh = timeline(ins, "number.dhw_set", DHW_CONF_C)
    in_k = [w for w in ins.writes() if t_k <= w[0] < t_k1]
    probe = t_k + timedelta(minutes=2)
    fails = []
    # supply: on through step k iff step k books a draw; idle may be held on by a minimum run, never past it
    if runs_k:
        if reading_at(sw, probe) != "on" or reading_at(sw, t_k1 - timedelta(seconds=1)) != "on":
            fails.append("supply not on in step k")
    else:
        if any(d == "switch" and s == "turn_on" for _t, d, s, _x in in_k):
            fails.append("supply switched on in an idle step")
        if reading_at(sw, t_k1 - timedelta(seconds=1)) != "off":
            fails.append("supply still on at the end of an idle step")
    modes_k = [x.get("option") for _t, d, _s, x in in_k if d == "select"]
    if cur == "idle":
        if modes_k:
            fails.append(f"mode written in idle step: {modes_k}")
    elif cur == "both":
        seq = [reading_at(md, t_k + timedelta(seconds=s)) for s in range(30, 15 * 60, 30)]
        first_dhw = next((i for i, m in enumerate(seq) if m == "DHW (Hot Water)"), None)
        first_heat = next((i for i, m in enumerate(seq) if m == "Heating"), None)
        if first_dhw is None or first_heat is None or first_heat < first_dhw:
            fails.append(f"both: hot water not first then house inside step k: {sorted(set(seq), key=seq.index)}")
    else:
        if reading_at(md, probe) != MODE_ROW[cur]:
            fails.append(f"mode {reading_at(md, probe)!r} != {MODE_ROW[cur]!r}")
    if runs_k:
        if reading_at(rs, probe) != sp_k:
            fails.append(f"indoor set-point {reading_at(rs, probe)} != optimal_setpoints[k]={sp_k}")
    if reading_at(dh, probe) != DHW_CONF_C:
        fails.append(f"tank set-point {reading_at(dh, probe)} != configured {DHW_CONF_C}")
    # writes landing late: a step-k-1 value written inside step k (a set-point write equal to sp[k-1])
    sp_prev = result.optimal_setpoints[K - 1]
    if sp_prev != sp_k and any(d == "number" and x.get("entity_id") == "number.room_set"
                               and float(x.get("value")) == sp_prev for _t, d, _s, x in in_k):
        fails.append("step k-1's indoor set-point written inside step k")
    first_sp = next((t for t, v in rs if t >= t_k and v == sp_k), None)
    lag = None if first_sp is None else (first_sp - t_k).total_seconds()
    one.last = (sw, md, t_k, t_k1)
    if verbose:
        print(f"# {prev}->{cur} phase={phase_s}s writes in step k:")
        for w in in_k:
            print("#    " + fmt(w))
    return fails, lag


async def main(args):
    rows = []
    a_fail = 0
    for phase in (5, 200, 440, 700, 890):
        fails, lag = await one("idle", "partial", phase, args.verbose)
        a_fail += bool(fails)
        print(f"# cell (a) idle->partial cycle phase {phase:>3}s in step k-1: "
              f"{'FAIL ' + '; '.join(fails) if fails else 'ok'}; indoor set-point reached sp[k] {lag}s after t_k")
    matrix = 0
    for prev in ("idle", "partial", "dhw"):
        for cur in ("idle", "partial", "full", "dhw", "both"):
            fails, lag = await one(prev, cur, 5, args.verbose)
            matrix += len(fails)
            rows.append((prev, cur, fails, lag))
            print(f"# {prev:>7} -> {cur:<7} {'FAIL ' + '; '.join(fails) if fails else 'ok'}; sp[k] reached at +{lag}s")
    # Hold (cycle late in step k-1, phase 440 s): the minimum hot-water leg (duty_switch._kept_leg,
    # mode_leg_dhw_min_minutes=10) carries k-1's hot-water mode into step k by design; the reading is the
    # seconds after t_k at which step k's Heating lands (10 min after the 06:22:20 DHW write).
    _f, _l = await one("dhw", "partial", 440, args.verbose)
    sw, md, t_k, t_k1 = one.last
    heat_at = next((t for t, v in md if t >= t_k and v == "Heating"), None)
    print(f"RESULT hold_dhw_leg_heating_lands_s={(heat_at - t_k).total_seconds() if heat_at else -1:.0f} s")
    # (A minimum run cannot carry an on into step k at a boundary: supply_hold._ends_soon refuses a start
    #  within MIN_RUN of a planned-off boundary; cell (c), m3_minrun_resolve.py, covers the re-solve.)
    # both followed by both: house minutes in step k (R2 sandwich merge serves k whole hot water)
    _f, _l = await one("idle", "both", 5, args.verbose, nxt="both")
    sw, md, t_k, t_k1 = one.last
    from m3_rig import seconds_where
    house = seconds_where(lambda r: r["m"] == "Heating", {"m": md}, t_k, t_k1)
    print(f"RESULT both_both_heating_s_in_k={house:.0f} s")
    _f, _l = await one("idle", "both", 5, args.verbose)
    sw, md, t_k, t_k1 = one.last
    dhw_s = seconds_where(lambda r: r["m"] == "DHW (Hot Water)", {"m": md}, t_k, t_k1)
    house = seconds_where(lambda r: r["m"] == "Heating", {"m": md}, t_k, t_k1)
    print(f"RESULT both_idle_dhw_s_in_k={dhw_s:.0f} s")
    print(f"RESULT both_idle_heating_s_in_k={house:.0f} s")
    print(f"RESULT a_oracle_k={K} index")
    print(f"RESULT a_violations={a_fail} count")
    print(f"RESULT matrix_violations={matrix} count")
    print(f"RESULT matrix_rows={len(rows)} count")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("p1",), default=None)
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    c0, t0 = time.process_time(), time.thread_time()
    ctx = p1_patch() if a.perturb == "p1" else contextlib.nullcontext()
    print(f"# perturb={a.perturb}")
    with ctx:
        run(main(a))
    footer(c0, t0)
