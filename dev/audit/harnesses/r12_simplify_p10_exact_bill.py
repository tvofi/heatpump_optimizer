#!/usr/bin/env python3
"""R12-SIMPLIFY-P10: what the tie blend in the capacity tariff's score is worth, on the exact bill.

Command (from the tree's root):
    PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r12_simplify_p10_exact_bill.py \\
        <out.tsv> <arm,..> [<rows>] [<first draw> <draws>]

Metric: per row and price draw, the production solver's plan at ONE objective,
its own with the capacity charge replaced by the billed one (``peak_cost``):
energy, comfort at the product's weights, the stores' end heat and the peak.
Arms, each a tariff function swapped in the running program:
  tree    the tree as it is
  null    the tree again: must read 0 on every row
  exact   the score's top-k is the billed sum; the descent keeps its smoothing (the
          tree's own rule where several peaks are billed, since R13-SEAM-SOLVE-RECORD)
  blend   the descent takes the score's top-k: one rule, the smooth descent gone
  smooth  the score takes the descent's top-k: one rule, the tie blend gone
  hard    PLANTED: the descent takes the billed sum, which must read worse; only a
          priced start descends on it, so ask it of ``month``'s ``_cycle`` rows
Rows: ``proof`` (the golden capacity tariffs and the rows with a peak of
today), ``month`` (rows against a month's threshold) or names.
Compare two output files, or two arms of one, with ``--table a.tsv:arm b.tsv:arm``.
``--day-peak`` asks the other question: whether a day's peak of 0 kW and no peak
give one threshold and one charge, over random trackers, tariffs and plans.

Null control: arm ``null`` against ``tree`` reads 0.000 % on every row; in
``--day-peak`` a planted peak of 8 kW moves the charge.
Expected at baseline ca2af75a9dacc7068d1746f81383be35eba31db9, ten draws, change
against ``tree`` (tolerance: the row's own ``se``): ``exact`` on ``proof`` +0.95 %
on the mean of rows; ``smooth`` on ``proof`` +0.15 %; ``blend`` on
``winter_two_zone_dhw+tariff_cycle`` +2.2 %; ``--day-peak`` 0 differences.
Machine: a shared Linux box; the numbers are plans, not timings.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib  # noqa: E402
import multiprocessing as mp  # noqa: E402
import sys  # noqa: E402
from dataclasses import replace  # noqa: E402
from datetime import datetime  # noqa: E402

sys.path[:0] = ["tests", "tests/hastub", "."]
import golden as G  # noqa: E402
import numpy as np  # noqa: E402

PK = G.HeatPumpOptimizer.__module__.rsplit(".", 1)[0]
O, T = (importlib.import_module(f"{PK}.{m}") for m in ("optimizer", "tariff"))
SCENES = dict(G.SCENARIOS)
TARIFF = {"peak_price_per_kw": 60.0, "peak_threshold_kw": 2.0, "peak_window_minutes": 60, "baseline_load_kw": 1.0}
BASES = ("winter_two_zone_dhw", "winter_single_dhw", "shoulder_two_zone", "extreme_prices")
for _b in BASES:
    for _tag, _opt in (("today", {**TARIFF, "peak_threshold_kw": 3.0, "peak_today": (G.START.toordinal(), 5.0)}),
                       ("tariff", TARIFF), ("tariff_cycle", {**TARIFF, "cycling_cost": 1.0})):
        SCENES[f"{_b}+{_tag}"] = {**SCENES[_b], "opt_overrides": {**(SCENES[_b].get("opt_overrides") or {}), **_opt}}
ROWS = {
    "proof": ["capacity_tariff", "capacity_tariff_15min", "tariff_plus_two_zone", *(f"{b}+today" for b in BASES)],
    "month": [f"{b}+{t}" for b in BASES for t in ("tariff", "tariff_cycle")],
}


def hard_rows(x, k, **_how):
    """The billed top-k of each row."""
    return np.sum(np.sort(x, axis=1)[:, -k:], axis=1)


_TIED, _DESCENT = T._plateau_aware_topk_sum_batch, T._descent_topk_sum_batch
ARMS = {
    "tree": {}, "null": {},
    "exact": {"_plateau_aware_topk_sum_batch": hard_rows},
    "blend": {"_descent_topk_sum_batch": lambda x, k: _TIED(x, k, blend_several=True)},
    "smooth": {"_plateau_aware_topk_sum_batch": lambda x, k, **_how: _DESCENT(x, k)},
    "hard": {"_descent_topk_sum_batch": hard_rows},
}


def solver_charge(power, house, bill, hinge_kw=None):
    """The solver's charge of one plan: row 0 of its own batch."""
    return float(T.peak_cost_batch(np.asarray(power, float)[None], house, bill, hinge_kw)[0])


def solve(task):
    name, arm, draw = task
    kept = {}
    real_make, real_opt = G.make, O.HeatPumpOptimizer.optimize
    old = {a: getattr(T, a) for a in ARMS[arm] if hasattr(T, a)}

    def make(**k):
        built = real_make(**k)
        if draw:
            built["prices"] = built["prices"] * (1 + 1e-3 * np.random.default_rng(draw).standard_normal(len(built["prices"])))
        return built

    def optimize(self, *a, **k):
        kept["r"], kept["o"] = real_opt(self, *a, **k), self
        return kept["r"]

    peaks = {}
    real_terms = O.HeatPumpOptimizer._grid_terms

    def terms(self, n, dt, start=None):
        peaks["bill"], peaks["base"] = self._peak_billing(n, dt, start), self.config.baseline_load_array(n)
        return real_terms(self, n, dt, start)

    try:
        for a in old:
            setattr(T, a, ARMS[arm][a])
        G.make, O.HeatPumpOptimizer.optimize, O.HeatPumpOptimizer._grid_terms = make, optimize, terms
        try:
            G.capture(name, SCENES[name])
        except SystemExit:
            pass  # golden's own refusal, after the solve
        r = kept["r"]
        power = np.asarray(r.power_schedule, float)
        if len(r.dhw_power_schedule):
            power = power + np.asarray(r.dhw_power_schedule, float)
        billed = T.peak_cost(power, peaks["base"], peaks["bill"])
        scored = solver_charge(power, peaks["base"], peaks["bill"])
        house = power + peaks["base"]
        return (name, arm, draw, r.objective_value - scored + billed, r.predicted_cost, r.deferred_energy_cost,
                billed, r.peak_cost, scored, float(house.max()))
    finally:
        for a, f in old.items():
            setattr(T, a, f)
        G.make, O.HeatPumpOptimizer.optimize, O.HeatPumpOptimizer._grid_terms = real_make, real_opt, real_terms


def read(spec):
    path, arm = spec.rsplit(":", 1)
    out = {}
    with open(path) as f:
        next(f)
        for line in f:
            c = line.rstrip("\n").split("\t")
            if c[1] == arm:
                out[c[0], int(c[2])] = float(c[3])
    return out


def table(a, b):
    a, b = read(a), read(b)
    pct = {}
    for key in sorted(set(a) & set(b)):
        pct.setdefault(key[0], []).append(100 * (b[key] / a[key] - 1))
    for row, v in pct.items():
        print(f"{row:34s} n={len(v):2d} mean {np.mean(v):+.3f} %  median {np.median(v):+.3f}  "
              f"[{min(v):+.2f} {max(v):+.2f}]  se {np.std(v, ddof=1) / len(v) ** .5 if len(v) > 1 else 0:.2f}")
    means = [np.mean(v) for v in pct.values()]
    print(f"rows {len(means)}: mean {np.mean(means):+.3f} %  median {np.median(means):+.3f}")


def day_peak(cases=4000):
    """``today_peak`` as it is against ``None`` in its place on a day without a billed peak."""
    rng = np.random.default_rng(1)
    idle = differ = planted = 0
    for _ in range(cases):
        m, k = int(rng.integers(0, 6)), int(rng.integers(1, 5))
        rule = T.CapacityTariff(enabled=True, price_per_kw=60.0, peaks_averaged=k, distinct_days=bool(rng.integers(0, 4)))
        days = sorted(rng.choice(np.arange(1, 28), m, replace=False))
        kept = T.PeakTracker(month="2026-03", peaks=sorted(map(float, rng.uniform(0, 9, m)), reverse=True),
                             peak_days=[f"2026-03-{d:02d}" for d in days])
        when = datetime(2026, 3, int(rng.integers(1, 28)), int(rng.integers(0, 24)))
        now = kept.today_peak(rule, when)
        none = now if now and now[1] > 0 else None
        month = kept.threshold_kw(rule)
        idle += now is not None and none is None
        bill = T.PeakBilling(month if np.isfinite(month) else 3.0, 20.0, 60, 0.25, k, distinct_days=rule.distinct_days,
                             window_days=T.plan_window_days(24, 60, when) if rng.random() < 0.8 else None, today_peak=now)
        plans, house = rng.uniform(0, 9, (3, 96)).round(int(rng.integers(0, 4))), np.ones(96)

        def charges(b):
            return [T.peak_cost(plans[0], house, b), solver_charge(plans[0], house, b),
                    solver_charge(plans[0], house, b, T.DESCENT_HINGE_KW), *T.peak_cost_batch(plans, house, b),
                    *T.peak_cost_batch(plans, house, b, T.DESCENT_HINGE_KW)]

        here = charges(bill)
        lifted = max(month, none[1]) if none and np.isfinite(month) else month
        differ += kept.threshold_kw(rule, when) != lifted or here != charges(replace(bill, today_peak=none))
        planted += here != charges(replace(bill, today_peak=(when.toordinal(), 8.0)))
    print(f"cases {cases}, on a day without a peak {idle}, differences {differ}; planted 8 kW differs in {planted}")


if __name__ == "__main__":
    if sys.argv[1] == "--day-peak":
        day_peak()
        sys.exit(0)
    if sys.argv[1] == "--table":
        table(*sys.argv[2:4])
        sys.exit(0)
    out, arms = sys.argv[1], sys.argv[2].split(",")
    which = sys.argv[3] if len(sys.argv) > 3 else "proof"
    first, draws = (int(v) for v in sys.argv[4:6]) if len(sys.argv) > 5 else (0, 10)
    todo = [(n, a, d) for d in range(first, first + draws) for n in ROWS.get(which, which.split(",")) for a in arms]
    with mp.get_context("fork").Pool(4) as pool, open(out, "w") as f:
        f.write("row\tarm\tdraw\texact_total\tenergy\tend_heat\tbilled_peak\tpublished_peak\tscored_peak\tmax_kw\n")
        for x in pool.imap_unordered(solve, todo):
            f.write("\t".join(f"{v:.6f}" if isinstance(v, float) else str(v) for v in x) + "\n")
            f.flush()
    print("DONE", len(todo))
