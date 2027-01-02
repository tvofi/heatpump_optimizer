# The rule of m4_done.py under a solver that plans again every 30 minutes on what it is told the pump drew.
#
# The solver: the first plan is right for the house, so it plans the way back to it. It reads the room as it is and
#   advances the floor by the draw it is told, as `_propagated_slab` does; the rest of the run in hand, or the next run,
#   then books the first plan's kWh less the surplus heat in floor and room. A house of two masses: FLOOR and ROOM.
# TOLD: mean (the cycle's mean draw, part 1b), one (the meter's reading at the solve, today), plan (no meter).
# LEVELS: free (a step books 0 or any level from the pump's lowest draw to its highest) or whole (0 or the first plan's).
# HAND: 1, a solve books the step in hand anew, as the product's (`plan_step_start`); 0, from the next step on.
# AGAIN: a run the solver has ended is started again only for this many of its steps' kWh, its price on a start; 0, always.
# REST=1: a pump the arbiter rests inside a booked run counts as at rest, so the price on a start is asked again; 0, as going on.
# IDLE: kW the meter shows at rest and on top of the pump's own draw.
# PHASE: minute of the half hour the solve lands on. METER as m4_done.py's.
# Metric, per run from its first step to the next run's: kWh drawn; kWh booked, what the plan in force as the run opens holds for
#   the whole run (`booked`), and the first plan's (`plan`); starts with the pause before; the house on the drawn heat less that on the plan's, K.
# Bar (--against): BAR prints what fails, per clause: kwh (over the larger of main's and the booked plus SLACK minutes at
#   the highest draw), near (further from the booked than main's, by more than the same SLACK; `near0` counts any more),
#   starts (row over main's, or a run by more than one), cold (house over 0.5 K under the plan's).
# Command: ARM=open TOLD=mean ENTITY_MIN=15 PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_solve.py --json now.json --against main.json
import argparse
import json
import multiprocessing as mp
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_done as done  # noqa: E402

runs, rate, arms, m4, pa = done.runs, done.rate, done.arms, done.m4, done.pa
TOLD, LEVELS, PHASE = os.environ.get("TOLD", "mean"), os.environ.get("LEVELS", "free"), int(os.environ.get("PHASE", "0"))
HAND = int(os.environ.get("HAND", "1"))
AGAIN = int(os.environ.get("AGAIN", "2"))
IDLE = float(os.environ.get("IDLE", "0.1"))
REST = os.environ.get("REST", "1") == "1"
CYCLE, SLACK, STEP_H = 30, float(os.environ.get("SLACK", "3")), m4.STEP_MIN / 60
FLOOR, ROOM, JOIN, LOSS = 6.0, 4.0, 1.0, 0.15  # kWh/K, kWh/K, kW/K, kW/K; HOUSE of m4_runs.py in two parts
SETS = {**runs.SETS, "first": runs.RUNS}
PUMPS = {**runs.PUMPS, **runs.SET_PUMPS}
CELLS = {"first": list(arms.CELLS), "3x3": runs.SET_CELLS, "4x1": runs.SET_CELLS}


class House:
    """Floor and room less those on the first plan, K; ``seen`` is the floor as the solver has it."""

    def __init__(self):
        self.floor = self.room = self.seen = 0.0

    def minute(self, extra_kw):
        q = JOIN * (self.floor - self.room)
        self.floor += (m4.Pump.COP * extra_kw - q) / FLOOR / 60
        self.room += (q - LOSS * self.room) / ROOM / 60

    def told(self, extra_kw, minutes):
        for _ in range(minutes):
            self.seen += (m4.Pump.COP * extra_kw - JOIN * (self.seen - self.room)) / FLOOR / 60

    def surplus_kwh(self):
        return (FLOOR * self.seen + ROOM * self.room) / m4.Pump.COP


def booked(first, k, kwh, whole_kw):
    """The run ``k`` steps are left of, booked at ``kwh``: its levels from the first step on."""
    if LEVELS == "whole":
        return [whole_kw] * max(0, round(kwh / (whole_kw * STEP_H)))
    if kwh < m4.F_KW * STEP_H / 2:
        return []
    n = max(1, min(k, int(kwh / (m4.F_KW * STEP_H))))
    while kwh / (n * STEP_H) > m4.P_KW:
        n += 1
    return [max(m4.F_KW, kwh / (n * STEP_H))] * n


def number(log, plan, name, flat=False):
    """What the row costs: the bill, the product's comfort terms at its defaults (optimizer.py `_comfort_terms_batch`: weight 5, 21 °C between
    19 and 23, a step's undershoot u and overshoot o as 5 (10 u^2 + 2 u + 5 o^2), the pull 0.125 (d / 2)^2), less the heat the house holds
    more than the plan's at the end, at the price of making it again (the lower quartile, `_refill_price`). The price moves each hour, lower
    in the hours the plan books than in the others; ``flat``: 1 in every hour."""
    rng, house, bill, comfort = random.Random("price" + name), House(), 0.0, 0.0
    hours = [(rng.uniform(0.5, 1.0) if any(plan[h * 60:h * 60 + 60]) else rng.uniform(1.0, 2.0)) for h in range(len(log) // 60 + 1)]
    hours = [1.0] * len(hours) if flat else hours
    for m, ((_n, kw, _q), p) in enumerate(zip(log, plan)):
        house.minute(kw - p)
        house.seen = house.floor
        bill += kw / 60 * hours[m // 60]
        if m % m4.STEP_MIN == m4.STEP_MIN - 1:
            u, o = max(0.0, -2.0 - house.room), max(0.0, house.room - 2.0)
            comfort += 5 * (10 * u * u + 2 * u + 5 * o * o) + 0.125 * (house.room / 2) ** 2
    return bill, comfort, -house.surplus_kwh() * sorted(hours)[len(hours) // 4]


def coord(make, first, book):
    class Coord(make):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.house, self.read, self.last = House(), [], None

        def arbiter_inputs(self):
            now = rate.CLOCK[0]
            m = int((now - m4.T0).total_seconds() // 60)
            if m != self.last:
                self.last = m
                self.pass_minute(m)
            return super().arbiter_inputs()

        def pass_minute(self, m):
            sched, planned = self.plan.power_schedule, first[min(m // m4.STEP_MIN, len(first) - 1)]
            truth = self.pump.s if self.pump.run else 0.0
            self.house.minute(truth - planned)
            kw = self.power
            self.read.append((kw if kw is not None and kw >= RAN else 0.0 if kw is not None else sched[min(m // m4.STEP_MIN, len(sched) - 1)], planned))
            if m and m % CYCLE == PHASE:
                self.solve(m, sched)
            for i, (a, n) in enumerate(runs.RUNS):
                if m == a * m4.STEP_MIN:
                    end = min([a + n + 8, *(b for b, _k in runs.RUNS if b > a)])
                    book[i] = sum(sched[a:end]) * STEP_H
                    book["n", i] = next((k for k, x in enumerate(sched[a:]) if not x), len(sched) - a)

        def solve(self, m, sched):
            n, plan_mean = len(self.read), sum(p for _k, p in self.read) / len(self.read)
            mean = sum(k for k, _p in self.read) / n
            told = {"mean": mean, "one": self.read[-1][0], "plan": plan_mean}[TOLD]
            self.house.told(told - plan_mean, n)
            self.read = []
            i = m // m4.STEP_MIN + (HAND == 0 and m % m4.STEP_MIN > 0)
            for a, k in runs.RUNS:
                if i < a + k:
                    break
            else:
                return
            at, level = max(i, a), first[a]
            left = i * m4.STEP_MIN - m  # minutes of the step in hand still to run as booked, or, below 0, gone of it
            under_way = left / 60 * (sched[i - 1] - first[i - 1]) if left > 0 else 0.0
            need = level * ((a + k - at) * STEP_H + (left / 60 if left < 0 and at == i else 0.0)) - self.house.surplus_kwh() - under_way
            state = self.pump.held.__dict__
            rests = REST and (bool(state.get("_done")) and state.get("_rests", False) or state.get("_tail", False))
            begun = m > a * m4.STEP_MIN if rests else at > a and not (sched[at] if m > at * m4.STEP_MIN else sched[at - 1])
            if begun and need < AGAIN * level * STEP_H:
                need = 0.0
            sched[at:a + k + 8] = ([*booked(first, a + k - at, need, level), *[0.0] * (k + 16)])[:a + k + 8 - at]
            self.plan._solve = m
    return Coord


RAN = 0.4
plain_run = rate.run


def series(job):
    name, pump, unit, cell = job
    runs.RUNS, arms.CELLS = SETS[name], CELLS[name]
    m4.F_KW, m4.P_KW, level = PUMPS[pump]
    arms.BASE["lvl"], log, book = level, [], {}
    total = runs.RUNS[-1][0] + runs.RUNS[-1][1] + 16
    space = [0.0] * total
    for a, n in runs.RUNS:
        space[a:a + n] = [level] * n
    kept, pump_cls = arms.Coord, arms.Pump
    arms.Coord = coord(kept, list(space), book)

    class Pump(pump_cls):
        def __init__(self, c, arm):
            super().__init__(c, arm)
            c.pump = self
    arms.Pump = Pump
    try:
        rate.run(unit, "each1", arms.CELLS[cell], idle=IDLE, space=space, log=log)
    finally:
        arms.Coord, arms.Pump = kept, pump_cls
    plan, edges = [0.0] * len(log), [a * m4.STEP_MIN for a, _n in runs.RUNS] + [len(log)]
    for a, n in runs.RUNS:
        plan[a * m4.STEP_MIN:(a + n) * m4.STEP_MIN] = [level] * (n * m4.STEP_MIN)
    house, least, most, cold = House(), 0.0, 0.0, [0.0] * len(runs.RUNS)
    for m, ((_n, kw, _q), p) in enumerate(zip(log, plan)):
        house.minute(kw - p)
        i = max(0, sum(m >= e for e in edges[:-1]) - 1)
        cold[i] = min(cold[i], house.room)
        least, most = min(least, house.room), max(most, house.room)
    out = []
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        out.append((round(sum(k for _n, k, _q in log[a:b]) / 60, 3), sum(n for n, _k, _q in log[a:b]), round(book.get(i, 0.0), 3), runs.RUNS[i][1] * level * STEP_H))
    parts = [[round(x, 3) for x in number(log, plan, n, f)] for n, f in (("|".join(map(str, job)), False), ("", True))]
    return "|".join(map(str, job)), {"parts": parts, "open": [book.get(("n", i), 0) for i in range(len(runs.RUNS))], "runs": out, "least": round(least, 2), "most": round(most, 2), "cost": round(sum(parts[0]), 3), "flat": round(sum(parts[1]), 3), "top": PUMPS[pump][1], "cold": [round(x, 3) for x in cold], "steps": [n for _a, n in runs.RUNS]}


def bar(row, base, ref):
    """The clauses ``row`` fails against ``base``; ``ref``: the booked is the plan as the run opened (2) or the first (3)."""
    bad, slack = set(), SLACK / 60 * row["top"]
    for a, b in zip(row["runs"], base["runs"]):
        book, theirs = a[ref], b[ref]
        if a[0] > max(b[0], book) + slack:
            bad.add("kwh")
        mine, main = abs(a[0] - book), abs(b[0] - theirs)
        bad |= {"near0"} if mine > main + 1e-3 else set()
        bad |= {"near"} if mine > main + slack else set()
        if a[1] > b[1] + 1:
            bad.add("starts")
    if sum(r[1] for r in row["runs"]) > sum(r[1] for r in base["runs"]):
        bad.add("starts")
    if row["least"] < -0.5:
        bad.add("cold")
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", action="append", choices=tuple(SETS))
    ap.add_argument("--rows", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--against")
    a = ap.parse_args()
    jobs = []
    for name in a.set or ("4x1", "3x3"):
        for pump in (("4", "6") if name == "first" else ("5", "8", "6b")):
            for unit in (("ret_cold", "ret_warm") if name == "first" else ("ret_cold",)):
                jobs += [(name, pump, unit, c) for c in range(len(CELLS[name]))]
    with mp.get_context("fork").Pool(int(os.environ.get("JOBS", os.cpu_count())), maxtasksperchild=4) as pool:
        rows = dict(pool.map(series, jobs, chunksize=1))
    if a.json:
        json.dump(rows, open(a.json, "w"))
    base = json.load(open(a.against)) if a.against else {}
    groups = {}
    for key, row in rows.items():
        groups.setdefault(key.rsplit("|", 1)[0], []).append(key)
        if a.rows:
            print("ROW", key, row, *(sorted(bar(row, base[key], r)) for r in (2, 3) if base))
    for g, keys in [*groups.items(), ("all", list(rows))]:
        all_ = [rows[k] for k in keys]
        tot = [sum(r[0] for r in x["runs"]) / sum(r[3] for r in x["runs"]) for x in all_]
        one = [r[0] - r[2] for x in all_ for r in x["runs"]]
        fails = []
        for ref, label in ((2, "booked"), (3, "plan")):
            bad = [bar(rows[k], base[k], ref) for k in keys] if base else []
            fails.append(label + ":" + ",".join(f"{c}={sum(c in b for b in bad)}" for c in ("kwh", "near", "near0", "starts", "cold")))
        print(f"RESULT {g:18s} rows={len(all_)} row/plan={min(tot):.2f}..{max(tot):.2f} run-booked={min(one):+.2f}..{max(one):+.2f}kWh"
              f" starts={sum(r[1] for x in all_ for r in x['runs'])} house={min(x['least'] for x in all_):+.2f}..{max(x['most'] for x in all_):+.2f}"
              + (" fails " + " ".join(fails) if base else ""), flush=True)


if __name__ == "__main__":
    main()
