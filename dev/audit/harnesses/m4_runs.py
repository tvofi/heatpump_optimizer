# Companion to m4_rate.py: several planned runs in a row on the same synthetic pump, so that what the
# power-feedback loop learned in one run is seen in the next.
#
# Metric: four planned runs of 2 hours, 2 hours apart, then one of 6 hours. Per run the mean measured
#   kW, the compressor starts in it, and with the pause before it; per row all starts, the electric
#   kWh drawn against the plan's, and how much warmer a house on that heat is than one on the plan's:
#   the least at any minute, and at the end (HOUSE; the pump's own model keeps its rooms at 21 C).
# Command (from the repository root):
#   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_runs.py [--arm NAME] [--cells 0,1,9] [--pump 6] [--level KW] [--off | --ideal] [--set 3x3|4x1] [--json FILE] [--against FILE]
# Pumps: 4 is 1.0 to 4.0 kW with 2.5 booked, 6 is 1.2 to 6.0 kW with 1.2 booked; --level books another. --off: the loop's option off.
# --ideal: no loop; the pump draws exactly the booked kW in every planned step, and its own rule runs the pauses.
# --json: write the rows. --against: a FILE from another tree; exit 1 where a run draws over 0.05 kW more, a row
#   starts more often over all five runs, or one run more than one start more in a row that is not under it in total.
# Null control: --off gives the same rows on any two trees that differ in the loop alone.
# --set: the second row set, cold water, other pumps and cells (SETS): three runs of 3 hours an hour apart, or four of
#   1 hour 4 hours apart; --pump then names one of 5 (1.0 to 5.0 kW, 1.6 booked), 8 (1.5 to 8.0, 3.0) and 6b (1.2 to 6.0, 2.0).
import argparse
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_rate as rate  # noqa: E402

arms, m4 = rate.arms, rate.m4
RUNS = ((2, 8), (18, 8), (34, 8), (50, 8), (66, 24))
PUMPS = {"4": (1.0, 4.0, 2.5), "6": (1.2, 6.0, 1.2)}
SETS = {"3x3": ((2, 12), (18, 12), (34, 12)), "4x1": ((2, 4), (22, 4), (42, 4), (62, 4))}
SET_PUMPS = {"5": (1.0, 5.0, 1.6), "8": (1.5, 8.0, 3.0), "6b": (1.2, 6.0, 2.0)}
SET_CELLS = list(itertools.product((0.06, 0.15), (0.5, 1.0, 2.0), (0.1, 0.5)))
KW_SPREAD = 0.05
#: kWh/K and kW/K of the house the heat goes into: a time constant of 67 hours.
HOUSE = 10.0, 0.15


def warmer(log, plan):
    """``(least, last)``: the house on ``log``'s heat less the one on ``plan``'s, K."""
    room, least = 0.0, 0.0
    for (_n, kw, _q), planned in zip(log, plan):
        room += (m4.Pump.COP * (kw - planned) - HOUSE[1] * room) / HOUSE[0] / 60
        least = min(least, room)
    return round(least, 3), round(room, 2)


class Ideal(arms.Pump):
    """The pump with exactly the plan's draw in a planned step; in a pause its own rule, on the target written."""

    PLAN = ()

    def _sub(self, dt):
        planned = self.PLAN[min(int(self.t + 1e-6), len(self.PLAN) - 1)]
        if not planned:
            return super()._sub(dt)
        self.starts += not self.run
        self.run, self.s, self.t = True, planned, self.t + dt
        self.tw += (self.COP * planned - self.UA * (self.tw - m4.ROOM_C)) / self.C_W * dt


def series(pump, unit, cell, off=False, ideal=False, booked=None):
    """One row: its runs as ``(kW, starts with the pause before, starts inside)``, and its totals."""
    m4.F_KW, m4.P_KW, level = PUMPS[pump]
    level = booked or level
    arms.BASE["lvl"], log = level, []
    space = [0.0] * (RUNS[-1][0] + RUNS[-1][1])
    for first, steps in RUNS:
        space[first:first + steps] = [level] * steps
    kept, Ideal.PLAN = arms.Pump, [kw for kw in space for _ in range(m4.STEP_MIN)]
    arms.Pump = Ideal if ideal else kept
    try:
        rate.run(unit, "each1", arms.CELLS[cell], idle=0.1, space=space, log=log, feedback=not off and not ideal)
    finally:
        arms.Pump = kept
    runs, last = [], 0
    for first, steps in RUNS:
        a, b = first * m4.STEP_MIN, (first + steps) * m4.STEP_MIN
        runs.append((round(sum(kw for _n, kw, _q in log[a:b]) / (b - a), 3), sum(n for n, _k, _q in log[last:b]), sum(n for n, _k, _q in log[a:b])))
        last = b
    return {"runs": runs, "starts": sum(n for _k, n, _i in runs), "kwh": round(sum(kw for _n, kw, _q in log) / 60, 2),
            "planned_kwh": level * sum(n for _f, n in RUNS) * m4.STEP_MIN / 60, "warmer": warmer(log, Ideal.PLAN)}


def worse(row, base):
    """What a row does worse than ``base``'s, in words."""
    out = [f"run {i} draws {a[0]:.2f}, not {b[0]:.2f}" for i, (a, b) in enumerate(zip(row["runs"], base["runs"]), 1) if a[0] > b[0] + KW_SPREAD]
    if row["starts"] > base["starts"]:
        out.append(f"{row['starts']} starts, not {base['starts']}")
    elif row["starts"] == base["starts"]:
        out += [f"run {i} starts {a[1]} times, not {b[1]}" for i, (a, b) in enumerate(zip(row["runs"], base["runs"]), 1) if a[1] > b[1] + 1]
    return out


def main():
    global RUNS, PUMPS
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", action="append", choices=rate.UNITS)
    ap.add_argument("--pump", action="append", choices=(*PUMPS, *SET_PUMPS))
    ap.add_argument("--set", choices=tuple(SETS))
    ap.add_argument("--level", type=float)
    ap.add_argument("--cells", default=",".join(map(str, range(len(arms.CELLS)))))
    ap.add_argument("--off", action="store_true")
    ap.add_argument("--ideal", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--against")
    a = ap.parse_args()
    if a.set:
        RUNS, PUMPS, arms.CELLS = SETS[a.set], SET_PUMPS, SET_CELLS
    base = json.load(open(a.against)) if a.against else {}
    rows, over = {}, 0
    for pump in a.pump or PUMPS:
        for unit in a.arm or (("ret_cold",) if a.set else rate.UNITS):
            for cell in map(int, a.cells.split(",")):
                key = f"{pump}|{unit}|{cell}"
                row = rows[key] = series(pump, unit, cell, a.off, a.ideal, a.level)
                bad = worse(row, base[key]) if key in base else []
                over += bool(bad)
                print(f"RESULT {key:14s} kw={[r[0] for r in row['runs']]} starts={[r[1] for r in row['runs']]} inside={[r[2] for r in row['runs']]}"
                      f" kwh={row['kwh']} planned={row['planned_kwh']} warmer={row['warmer']}{'  WORSE ' + '; '.join(bad) if bad else ''}", flush=True)
                if a.json:
                    with open(a.json, "w") as out:
                        json.dump(rows, out)
    print(f"RESULT rows={len(rows)} worse={over}")
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
