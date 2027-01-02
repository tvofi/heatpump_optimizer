# Control laws for the space set-point against main's rule, paired, by "the one number", over m4_solve.py's
# re-solving planner and m4_bar.py's rows.
#
# Metric: per row and solve minute, d = cost(arm) - cost(main), cost being `number` of m4_solve.py (bill, comfort,
#   less the heat left in the house at the end); per row the mean of d over the solve minutes and its standard error
#   (sd with n - 1, over sqrt(n); 0 for one minute). WORSE: mean > se and mean > 0.0005. BETTER: mean < -se.
#   Every count is given as moving price / one price. `starts`: compressor starts summed over rows and minutes.
#   `absdev_kw`: mean |kW drawn - kW booked| over the booked steps from each run's second step on, booked being the
#   plan as the row ends it (a step gone by is not booked again). `maxroom`: the house above and below the plan's, K.
# Command (repository root):
#   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m5_level.py --arm p --arm pi:hold+aw+rise+keep \
#       (--rows seen|check [--every N] | --draw SEED:N[:long] ...) [--plant NAME] [--phases 0,5,10] [--json FILE]
#   Seeds 5 and 6 are m4_bar.py's unseen rows and are refused.
# Laws (--arm): main, the production `_feedback`; p, m4_arms.law without its trim; pi:a+b, with the trim and those
#   options; any of them with `@GAIN=1.5,TRIM_RATE=0.05,TRIM_MAX_K=3`; a name in LAWS below, looked up first;
#   bad, below.
# Controls: --null runs main against main and every d must be exactly 0. --arm bad writes the gate on every pass the
#   loop serves and must come out WORSE. Exit 1 where a control does not do that.
import argparse
import asyncio
import json
import math
import multiprocessing as mp
import os
import random
import statistics
import sys
import time
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_arms as arms  # noqa: E402

pa = arms.pa
MAIN = pa._feedback  # before m4_done.py, which m4_bar imports, replaces it
import m4_bar as bar  # noqa: E402

solve = bar.solve
PARTS = ("bill", "comfort", "end")
#: Minutes between two solves (--cycle): the product's default is 30, its form's longest 120.
CYCLE = [30]
GLOBALS = ("GAIN", "TRIM_RATE", "TRIM_MAX_K")


def bad(held, inp, now, base, on):
    """The red control: the gate on every pass the loop serves."""
    if not on:
        return MAIN(held, inp, now, base, on)
    held.feedback = None
    return pa._gate_c(inp)


#: Further laws, name -> callable(held, inp, now, base, on).
LAWS = {}


def _p(*opts):
    """The proportional law of m4_arms with the named options of its own."""
    def law(held, inp, now, base, on):
        arms.TRIM[0] = False
        arms.OPT.clear()
        arms.OPT.update(opts)
        return arms.law(held, inp, now, base, on)
    return law


def _level(gain=2.0, down=None, up=False, share=None, soft=False):
    """The clean level law: while the compressor runs, the target is the controlled temperature plus ``gain`` K for each
    kW the draw is under the booked level, never over the open-loop target nor more than FEEDBACK_DOWN_K under the
    controlled temperature. Before it runs: the open-loop target. No memory of any kind."""
    def law(held, inp, now, base, on):
        pa = arms.pa
        held.feedback = None
        cv = arms._cv(inp) if on else None
        power = pa.finite_float(inp.measured_power_kw)
        if base is None or cv is None or power is None:
            held.__dict__.pop("_asked", None)
            return base
        if power < pa.ran_kw(inp):  # the start: the water plus the lift that starts the pump, the open-loop target after the hold
            asked = held.__dict__.setdefault("_asked", now)
            if not soft or pa.utc_elapsed_seconds(now, asked) >= pa.FEEDBACK_START_HOLD.total_seconds():
                return base
            return min(base, pa._bounded(inp, "space_setpoint", pa._map_inputs(inp, now, False).floor_c, rounding="nearest") or base)
        held.__dict__.pop("_asked", None)
        clear, _lowest = pa._heating_floor_c(inp)
        lows = [cv - (pa.FEEDBACK_DOWN_K if down is None else down), clear, pa._setpoint_limits_c(inp)[0]]
        lo = max(v for v in lows if v is not None)
        hi = max(base, lo)
        aim = pa._step_kw(inp.plan, now) or 0.0
        if share is not None:  # a pump at its floor stops once the target is under its water: aim a share above the floor
            aim = max(aim, (1 + share) * (pa.finite_float(pa._band_kw(inp)[0]) or 0.0))
        want = cv + gain * (aim - power)
        want = min(max(want, lo), hi)
        lo = want if up else lo  # up: rounded up on the entity's step, so rounding never puts the target under the water
        out = pa._bounded(inp, "space_setpoint", want, pa._gate_floor_c(inp.config), lo=lo, hi=hi)
        recorded = held.written.get("space_setpoint")
        if out is not None and recorded is not None and recorded[0] != out:
            held.written.pop("space_setpoint", None)  # sent whenever it moves, as _note_sent does
        return out
    return law


LAWS["open"] = lambda held, inp, now, base, on: setattr(held, "feedback", None) or base  # no loop
def _learn(tau=10.0, gain=1.0, share=0.1, most=1.5, closing=False, band=False, window=False):
    """The level law with the offset between Home Assistant's reading and the pump's own learnt from the same error.

    target = cv + offset + e, e = gain * (aim - draw) no lower than -FEEDBACK_DOWN_K; the offset moves by e, held within
    +/- FEEDBACK_DOWN_K, per ``tau`` minutes, also through a stop inside the run (a stop is a draw of 0), and outlives the
    run, since it belongs to the sensors. It does not move where the gate holds the target (no authority)."""
    def law(held, inp, now, base, on):
        pa, st = arms.pa, held.__dict__
        held.feedback = None
        cv = arms._cv(inp) if on else None
        power = pa.finite_float(inp.measured_power_kw)
        if base is None or cv is None or power is None:
            st.pop("_run", None)
            return base
        run = st.setdefault("_run", {"asked": now, "ran": False, "seen": now})
        minutes, run["seen"] = min(pa.utc_elapsed_seconds(now, run["seen"]) / 60.0, 3.0), now
        running = power >= pa.ran_kw(inp)
        if running:
            run["ran"], run["asked"] = True, now
        aim = max(pa._step_kw(inp.plan, now) or 0.0, (1 + share) * (pa.finite_float(pa._band_kw(inp)[0]) or 0.0))
        e = max(gain * (aim - (power if running else 0.0)), -pa.FEEDBACK_DOWN_K)
        clear, _lowest = pa._heating_floor_c(inp)
        off = st.get("_offset", 0.0)
        draw, last = (power if running else 0.0), run.get("draw", 0.0)
        run["draw"] = draw
        # closing: a draw on its way to the level shows the reading is right; only one that is not teaches an offset
        still = not closing or (draw - last) * (aim - draw) <= 0
        if window:  # the error against the one a start hold ago; younger than that, a run teaches nothing but by a stop
            errs = run.setdefault("errs", [])
            errs.append((now, abs(aim - draw)))
            while len(errs) > 1 and pa.utc_elapsed_seconds(now, errs[1][0]) >= pa.FEEDBACK_START_HOLD.total_seconds():
                errs.pop(0)
            old = pa.utc_elapsed_seconds(now, errs[0][0]) >= pa.FEEDBACK_START_HOLD.total_seconds()
            still = (old or not running) and errs[-1][1] >= errs[0][1]
        if band and abs(aim - draw) <= share * aim:
            still = False
        if run["ran"] and still and cv + off + e >= clear:
            off = st["_offset"] = min(max(off + min(e, pa.FEEDBACK_DOWN_K) * minutes / tau, -most), most)
        if not running:
            if pa.utc_elapsed_seconds(now, run["asked"]) >= pa.FEEDBACK_START_HOLD.total_seconds():
                return base
            return min(base, pa._bounded(inp, "space_setpoint", pa._map_inputs(inp, now, False).floor_c) or base)
        lo = max(v for v in (cv + off - pa.FEEDBACK_DOWN_K, clear, pa._setpoint_limits_c(inp)[0]) if v is not None)
        hi = max(base, lo)
        want = min(max(cv + off + e, lo), hi)
        out = pa._bounded(inp, "space_setpoint", want, pa._gate_floor_c(inp.config), lo=want, hi=hi)
        recorded = held.written.get("space_setpoint")
        if out is not None and recorded is not None and recorded[0] != out:
            held.written.pop("space_setpoint", None)
        return out
    return law


def _follow(tau=5.0, gain=1.0, share=0.1, most=1.5, band=False, wanted=False, top=False, ceiling=False,
            round_mode="up"):
    """The level law, the offset learnt only from a pump that does not follow the target it was sent.

    target = cv + offset + e, e = gain * (aim - draw), no lower than -FEEDBACK_DOWN_K, rounded up on the entity's step.
    Each pass: the last target asked for more, or less, by ``ask`` = sent - (cv + offset) then; where the draw did not
    move that way, or the pump stopped (then ask is up), the offset moves by ask, held within +/- FEEDBACK_DOWN_K, per
    ``tau`` minutes. It belongs to the sensors, so it outlives the run; the gate's bound teaches nothing."""
    def law(held, inp, now, base, on):
        pa, st = arms.pa, held.__dict__
        held.feedback = None
        cv = arms._cv(inp) if on else None
        power = pa.finite_float(inp.measured_power_kw)
        if base is None or cv is None or power is None:
            st.pop("_run", None)
            return base
        run = st.get("_run")
        if run is not None and pa.utc_elapsed_seconds(now, run["seen"]) > pa.FEEDBACK_WINDOW.total_seconds():
            run = None  # main's 3-minute drop after passes that skipped the loop
        if run is None:
            run = st["_run"] = {"asked": now, "seen": now, "ask": None, "draw": 0.0}
        minutes, run["seen"] = min(max(0.0, pa.utc_elapsed_seconds(now, run["seen"])) / 60.0, 3.0), now
        running, down = power >= pa.ran_kw(inp), pa.FEEDBACK_DOWN_K
        draw, off = (power if running else 0.0), st.get("_offset", 0.0)
        aim = max(pa._step_kw(inp.plan, now) or 0.0, (1 + share) * (pa.finite_float(pa._band_kw(inp)[0]) or 0.0))
        if top and aim >= (pa.finite_float(pa._band_kw(inp)[1]) or 0.0):  # no level between the floor and the top to hold
            st.pop("_run", None)
            return base
        ask = run["ask"]
        if not running and pa.utc_elapsed_seconds(now, run["asked"]) >= pa.FEEDBACK_START_HOLD.total_seconds():
            ask = run["ask"] = None
        if ask is not None:
            ask = ask if running else down
            if (not running or ask * (draw - run["draw"]) <= 0) and not (band and abs(aim - draw) <= share * aim):
                off = st["_offset"] = min(max(off + min(max(ask, -down), down) * minutes / tau, -most), most)
        run["draw"] = draw
        if not running:
            if pa.utc_elapsed_seconds(now, run["asked"]) >= pa.FEEDBACK_START_HOLD.total_seconds():
                return base
            return min(base, pa._bounded(inp, "space_setpoint", pa._map_inputs(inp, now, False).floor_c) or base)
        run["asked"] = now
        clear, _lowest = pa._heating_floor_c(inp)
        level = cv + off
        lo = max(v for v in (level - down, clear, pa._setpoint_limits_c(inp)[0]) if v is not None)
        hi = max(base, lo)
        if ceiling:  # main's own upper bound: the heating ceiling and the controller's limit, not the open-loop target
            limit = pa._space_limit_c(inp)
            hi = min([pa._heat_ceiling_c(inp.config)] + ([limit] if limit is not None and limit >= _lowest else []))
        want = min(max(level + gain * (aim - draw), lo), hi)
        rlo, rhi = (want, hi) if round_mode == "up" else (lo, want) if round_mode == "down" else (lo, hi)
        out = pa._bounded(inp, "space_setpoint", want, pa._gate_floor_c(inp.config), lo=rlo, hi=rhi)
        run["ask"] = 0.0 if out is None or level < clear else out - level
        if wanted and run["ask"]:  # what the law wanted, and nothing where rounding sent the pump the other way
            run["ask"] = want - level if (want - level) * run["ask"] > 0 else 0.0
        recorded = held.written.get("space_setpoint")
        if out is not None and recorded is not None and recorded[0] != out:
            held.written.pop("space_setpoint", None)
        return out
    return law


LAWS.update(follow=_follow(), follow10=_follow(10.0), followb=_follow(band=True),
            hold10=_follow(10.0, wanted=True), hold5=_follow(5.0, wanted=True), final=_follow(5.0, wanted=True, top=True),
            bound=_follow(5.0, wanted=True, top=True, ceiling=True),
            boundn=_follow(5.0, wanted=True, top=True, ceiling=True, round_mode="nearest"),
            boundd=_follow(5.0, wanted=True, top=True, ceiling=True, round_mode="down"))
LAWS.update(learn=_learn(), learn5=_learn(5.0), learn20=_learn(20.0),
            learnc=_learn(closing=True), learnc5=_learn(5.0, closing=True), learnb=_learn(closing=True, band=True), learnb5=_learn(5.0, closing=True, band=True),
            learnw=_learn(5.0, window=True), learnwb=_learn(5.0, window=True, band=True), learnwb10=_learn(10.0, window=True, band=True))
LAWS.update(p_cap=_p("cap"), p_nogap=_p("nogap"), p_nogap_rise=_p("nogap", "rise"),
            level=_level(), level_g1=_level(1.0), level_g4=_level(4.0), level_d1=_level(down=0.1), level_d10=_level(down=1.0),
            up=_level(up=True), up_g1=_level(1.0, up=True), up_g4=_level(4.0, up=True), up_d1=_level(down=0.1, up=True),
            aim=_level(up=True, share=0.1), aim20=_level(up=True, share=0.2), aim_g1=_level(1.0, up=True, share=0.1), aim_near=_level(share=0.1),
            soft=_level(1.0, up=True, share=0.1, soft=True), soft_g2=_level(2.0, up=True, share=0.1, soft=True))


def install(spec):
    """The law ``spec`` names, with this process's m4_arms globals set for it."""
    if spec in LAWS:
        return LAWS[spec]
    name, _, over = spec.partition("@")
    for item in filter(None, over.split(",")):
        key, value = item.split("=")
        if key not in GLOBALS:
            raise ValueError(f"unknown override {key!r} in {spec!r}")
        setattr(arms, key, float(value))
    if name in LAWS:
        return LAWS[name]
    if name in ("main", "bad"):
        return MAIN if name == "main" else bad
    kind, _, opts = name.partition(":")
    if kind not in ("p", "pi") or (kind == "p" and opts):
        raise ValueError(f"unknown law {spec!r}")
    arms.LADDER[0], arms.TRIM[0] = False, kind == "pi"
    arms.OPT.clear()
    arms.OPT.update(filter(None, opts.split("+")))
    return arms.law


def one(job):
    """One row at one solve minute under one law, in a process of its own; the setup is m4_bar.one's."""
    started = time.monotonic()
    tag, spec, plant, phase, row = job
    loop = asyncio.new_event_loop()
    asyncio.run = loop.run_until_complete
    if plant == "on/off":
        _low, top, level = solve.PUMPS[row[1]]
        solve.PUMPS[row[1]] = top - 0.01, top, level
    solve.m4.Pump.C_W, solve.m4.Pump.UA, solve.FLOOR, solve.ROOM, solve.LOSS = bar.PLANTS[plant]
    solve.CYCLE, solve.PHASE = CYCLE[0], phase
    solve.rate.random = SimpleNamespace(Random=lambda _seed: random.Random(5))

    law, errors, served = install(spec), [], [0]

    def feedback(held, inp, now, base, on, *_rest):
        served[0] += bool(on)
        try:
            return law(held, inp, now, base, on)
        except Exception as err:  # the arbiter may swallow it, and the row would read as a result
            errors.append(repr(err))
            raise
    pa._feedback = feedback

    seen, plain_pump, plain_run = {}, arms.Pump, solve.rate.run

    class Pump(plain_pump):
        def __init__(self, c, arm):
            super().__init__(c, arm)
            seen["coord"] = c

    def run(*a, **k):
        seen["log"] = k["log"]
        return plain_run(*a, **k)
    arms.Pump, solve.rate.run = Pump, run
    key, out = solve.series(row)
    if errors or not served[0]:
        raise RuntimeError(f"{spec} {key} phase {phase}: law served {served[0]} passes, errors {errors[:3]}")

    # per planned run, from the log: the house against the plan's, and the draw against the booked, step by step
    log, sched, step = seen["log"], seen["coord"].plan.power_schedule, solve.m4.STEP_MIN
    runs_, level = solve.SETS[row[0]], solve.PUMPS[row[1]][2]
    edges = [a * step for a, _n in runs_] + [len(log)]
    plan = [0.0] * len(log)
    for a, n in runs_:
        plan[a * step:(a + n) * step] = [level] * (n * step)
    house, above, below = solve.House(), [0.0] * len(runs_), [0.0] * len(runs_)
    for m, ((_n, kw, _q), p) in enumerate(zip(log, plan)):
        house.minute(kw - p)
        i = max(0, sum(m >= e for e in edges[:-1]) - 1)
        above[i], below[i] = max(above[i], house.room), max(below[i], -house.room)
    each = []
    for i, (a, _n) in enumerate(runs_):
        end = runs_[i + 1][0] if i + 1 < len(runs_) else len(log) // step
        gaps = [abs(sum(kw for _s, kw, _q in log[k * step:(k + 1) * step]) / step - sched[k])
                for k in range(a + 1, min(end, len(sched))) if sched[k] and (k + 1) * step <= len(log)]
        drawn, starts, booked, _planned = out["runs"][i]
        each.append({"drawn": drawn, "booked": booked, "starts": starts, "above": round(above[i], 3),
                     "below": round(below[i], 3), "gap_sum": round(sum(gaps), 4), "gap_steps": len(gaps)})
    res = {"cost": out["cost"], "flat": out["flat"], "parts": dict(zip(PARTS, out["parts"][0])),
           "flat_parts": dict(zip(PARTS, out["parts"][1])), "runs": each,
           "drawn": round(sum(r["drawn"] for r in each), 3), "booked": round(sum(r["booked"] for r in each), 3),
           "starts": sum(r["starts"] for r in each), "above": max(above), "below": max(below),
           "gap_sum": sum(r["gap_sum"] for r in each), "gap_steps": sum(r["gap_steps"] for r in each),
           "seconds": time.monotonic() - started}
    return tag, key, phase, res


def rows_of(a):
    """The rows asked for, registered with the planner."""
    out = list(bar.rows(a.rows)[::a.every]) if a.rows else []
    seeds = set()
    for text in a.draw or ():
        seed, n, *long = text.split(":")
        seed, n = int(seed), int(n)
        if abs(seed) in (5, 6):  # random.Random takes a seed's size, so -5 draws 5's rows
            sys.exit("refused: seeds 5 and 6 are the unseen rows")
        if long not in ([], ["long"]) or seed in seeds:
            sys.exit(f"bad --draw {text}: SEED:N[:long], each seed once")
        seeds.add(seed)
        before = {f"{seed}-{i}": solve.SETS.get(f"{seed}-{i}") for i in range(n)}
        out += bar.draw(seed, n, bool(long))
        if any(v is not None and v != solve.SETS[k] for k, v in before.items()):
            sys.exit(f"bad --draw {text}: it would replace rows m4_bar already has under those names")
    if not out:
        sys.exit("no rows: give --rows or --draw")
    if a.unit:  # the same rows on another install: its water unit and which temperature is read
        out = [(r[0], r[1], a.unit, *r[3:]) for r in out]
    return list(dict.fromkeys(out))


def stat(values):
    mean = statistics.fmean(values)
    return mean, statistics.stdev(values) / math.sqrt(len(values)) if len(values) > 1 else 0.0


def judge(mine, main, keys, phases):
    """Per row: mean and se of d for both prices, the parts' mean change, starts."""
    out = {}
    for k in keys:
        a, b = [mine[k, p] for p in phases], [main[k, p] for p in phases]
        row = {"starts_main": sum(x["starts"] for x in b), "starts_arm": sum(x["starts"] for x in a)}
        for what, parts in (("cost", "parts"), ("flat", "flat_parts")):
            d = [x[what] - y[what] for x, y in zip(a, b)]
            mean, se = stat(d)
            row[what] = {"d": d, "mean": mean, "se": se, "worse": mean > se and mean > 0.0005, "better": mean < -se,
                         "parts": {n: statistics.fmean(x[parts][n] - y[parts][n] for x, y in zip(a, b)) for n in PARTS}}
        out[k] = row
    return out


def report(name, plant, judged, mine, main):
    def both(f, fmt="{}"):
        return "/".join(fmt.format(f(w)) for w in ("cost", "flat"))

    def total(got, field):
        return sum(r[field] for r in got.values())

    def gap(got):
        return total(got, "gap_sum") / max(1, total(got, "gap_steps"))
    n = len(judged)
    print(f"RESULT arm={name} plant={plant} rows={n}"
          f" worse={both(lambda w: sum(r[w]['worse'] for r in judged.values()))}"
          f" better={both(lambda w: sum(r[w]['better'] for r in judged.values()))}"
          f" sum_mean={both(lambda w: sum(r[w]['mean'] for r in judged.values()), '{:+.3f}')}"
          f" starts main={total(main, 'starts')} arm={total(mine, 'starts')}"
          f" absdev_kw main={gap(main):.3f} arm={gap(mine):.3f}"
          f" maxroom main=+{max(r['above'] for r in main.values()):.2f}/-{max(r['below'] for r in main.values()):.2f}"
          f" arm=+{max(r['above'] for r in mine.values()):.2f}/-{max(r['below'] for r in mine.values()):.2f} K")
    for what, label in (("cost", "moving price"), ("flat", "one price")):
        for k, r in sorted(((k, r) for k, r in judged.items() if r[what]["worse"]), key=lambda x: -x[1][what]["mean"]):
            x = r[what]
            print(f"  WORSE {label:12s} {k} mean={x['mean']:+.3f} se={x['se']:.3f} "
                  + " ".join(f"{p}={x['parts'][p]:+.3f}" for p in PARTS)
                  + f" starts main={r['starts_main']} arm={r['starts_arm']}")


def main():
    began = time.monotonic()
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", action="append", default=[])
    ap.add_argument("--rows", help="seen or check")
    ap.add_argument("--every", type=int, default=1, help="each N-th row of --rows")
    ap.add_argument("--draw", action="append", help="SEED:N[:long]")
    ap.add_argument("--plant", choices=tuple(bar.PLANTS), default="floor")
    ap.add_argument("--phases", default="0,5,10,15,20,25")
    ap.add_argument("--unit", choices=tuple(arms.ARMS), help="put every row on this set-point unit")
    ap.add_argument("--cycle", type=int, default=30, help="minutes between two solves; phases stay under it")
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    a = ap.parse_args()
    if a.rows not in (None, "seen", "check"):
        sys.exit(f"refused: --rows {a.rows}; only seen or check")
    CYCLE[0] = a.cycle
    names = list(dict.fromkeys(a.arm))
    for spec in names:  # an unknown law fails here, not in a worker
        kept = [getattr(arms, g) for g in GLOBALS]
        install(spec)
        for g, v in zip(GLOBALS, kept):
            setattr(arms, g, v)
    rows, phases = rows_of(a), [int(p) for p in a.phases.split(",")]
    tags = {"main": "main", **{n: n for n in names}, **({"null": "main"} if a.null else {})}
    jobs = [(tag, spec, a.plant, p, r) for tag, spec in tags.items() for r in rows for p in phases]
    got = {tag: {} for tag in tags}
    with mp.get_context("fork").Pool(a.jobs, maxtasksperchild=1) as pool:
        for tag, key, phase, res in pool.imap_unordered(one, jobs, chunksize=1):
            got[tag][key, phase] = res
    keys = ["|".join(map(str, r)) for r in rows]
    failed, out = 0, {}
    for tag in tags:
        if tag == "main" and len(tags) > 1:
            continue
        judged = judge(got[tag], got["main"], keys, phases)
        report(tag, a.plant, judged, got[tag], got["main"])
        out[tag] = judged
        if tag == "null":
            nonzero = sum(d != 0 for r in judged.values() for w in ("cost", "flat") for d in r[w]["d"])
            print(f"RESULT null: {nonzero} of {2 * len(keys) * len(phases)} d are not exactly 0")
            failed += nonzero > 0
        if tag == "bad":
            red = any(r[w]["worse"] for r in judged.values() for w in ("cost", "flat"))
            print(f"RESULT control bad: {'WORSE, as it must' if red else 'NOT worse: the control failed'}")
            failed += not red
    busy = [r["seconds"] for runs_ in got.values() for r in runs_.values()]
    print(f"TIME wall={time.monotonic() - began:.1f}s row-runs={len(busy)} s_per_row_run={statistics.fmean(busy):.2f}"
          f" processes={a.jobs}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump({"plant": a.plant, "phases": phases, "rows": keys, "judged": out,
                       "runs": {tag: {f"{k}@{p}": r for (k, p), r in runs_.items()} for tag, runs_ in got.items()}}, f)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
