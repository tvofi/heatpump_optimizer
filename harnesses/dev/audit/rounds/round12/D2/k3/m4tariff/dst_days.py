"""M4 dst-and-month-days: 23-hour, 25-hour and month-boundary days priced once per step.

Metric (one line): per day cell, the number of published price entries (15-min and
hourly) the real `HeatPumpOptimizerCoordinator._price_series` prices a number of
times != entry_minutes/15 over the local day (plan grid), the number of steps whose
grid fee (`GridFeeSchedule.fee_vector`, rules mode, via `_price_series`) differs from
the rule evaluated at the step's real local wall time, the number of real metering
windows `PeakTracker.observe` meters != once (hourly and 15-min windows), and
for month_boundary the kWh of a settled interval straddling local midnight that the
real `_accumulate_energy` books into the month the energy was not drawn in.
Count keys: step prices delivered by the seam; tracker peaks list; ledger month lines.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/dst_days.py [--perturb wall] [--settle-start HH:MM]
Expected: every count 0 (exact, integers); misbooked kWh reported as measured.
Perturbation: --perturb wall replaces `coordinator.utc_step_starts` with a wall-clock
walk (start + k*15 min, the pre-#243 rule): the 23h/25h plan counts must move > 0.
--settle-start 23:30 (interval ends on local midnight) moves misbooked kWh to 0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _rig  # noqa: E402
from _rig import np, datetime, timedelta, timezone, dt_util, STHLM, UTC  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from unittest import mock  # noqa: E402
import heatpump_optimizer.coordinator as C  # noqa: E402
from heatpump_optimizer.tariff import CapacityTariff, PeakTracker  # noqa: E402

PERTURB = "--perturb" in sys.argv
EPOCH = datetime(2026, 1, 1, tzinfo=UTC)
DAYS = {
    "23h": datetime(2026, 3, 29, tzinfo=STHLM),
    "25h": datetime(2026, 10, 25, tzinfo=STHLM),
    "month_boundary": datetime(2026, 1, 31, tzinfo=STHLM),
}
RULES = "22:00-06:00 = 0.20, 06:00-22:00 = 0.45, Sat-Sun 10:00-14:00 = 0.05"


def rule_fee(local):
    h = local.hour + local.minute / 60
    fee = 0.20 if (h >= 22 or h < 6) else 0.45
    if local.weekday() >= 5 and 10 <= h < 14:
        fee += 0.05
    return fee


def qidx(t):
    return int((t.astimezone(UTC) - EPOCH).total_seconds() // 900)


def wall_steps(start, n, step, offset=0):
    return [start + step * (offset + i) for i in range(n)]


def plan_counts(day, minutes, fee):
    start_utc = (day - timedelta(days=1)).astimezone(UTC)
    entries = _rig.entries_from(lambda t: float(qidx(t)), start_utc, 72, minutes)
    extra = {"grid_fee_mode": "rules", "grid_fee_rules": RULES, "grid_fee_fixed": 0.0} if fee else {}
    c = _rig.coord(entries, **extra)
    nxt = (day + timedelta(days=1)).replace(hour=0)
    nxt = datetime(nxt.year, nxt.month, nxt.day, tzinfo=STHLM)
    real_steps = int((nxt.astimezone(UTC) - day.astimezone(UTC)).total_seconds() // 900)
    dt_util.freeze(day.replace(hour=0, minute=7))
    try:
        if PERTURB:
            with mock.patch.object(C, "utc_step_starts", wall_steps):
                out = c._price_series(real_steps, day, 0)
        else:
            out = c._price_series(real_steps, day, 0)
    finally:
        dt_util.freeze(None)
    prices = out[0]
    if fee:
        starts = C.utc_step_starts(day, real_steps, C.FORECAST_STEP, 0)
        spot = np.array([float(qidx(s) - (qidx(s) % (minutes // 15))) for s in starts])
        want = spot + np.array([rule_fee(s.astimezone(STHLM)) for s in starts])
        return real_steps, int(np.sum(np.abs(prices - want) > 1e-9))
    # entries of the day: each must be priced minutes/15 times
    per = minutes // 15
    hits = {}
    for p in prices:
        hits[int(p)] = hits.get(int(p), 0) + 1
    q0 = qidx(day)
    want_keys = set(range(q0 - q0 % per, q0 + real_steps, per))
    bad = sum(1 for k in want_keys if hits.get(k, 0) != per) + sum(1 for k in hits if k not in want_keys)
    return real_steps, bad


def tracker_counts(day, window):
    tariff = CapacityTariff(enabled=True, price_per_kw=50.0, peaks_averaged=100,
                            window_minutes=window, distinct_days=False)
    tr = PeakTracker()
    t = day.astimezone(UTC)
    nxt = datetime((day + timedelta(days=1)).year, (day + timedelta(days=1)).month,
                   (day + timedelta(days=1)).day, tzinfo=STHLM).astimezone(UTC)
    real_windows = int((nxt - t).total_seconds() // (window * 60))
    want_sum = 0.0
    while t < nxt + timedelta(minutes=window):  # one sample into the next day closes the last window
        w = int((t - EPOCH).total_seconds() // (window * 60))
        kw = 1.0 + 0.001 * (w % 997)
        tr.observe(t.astimezone(STHLM), kw, tariff)
        t += timedelta(minutes=1)
    for i in range(real_windows):
        w = int((day.astimezone(UTC) + timedelta(minutes=window * i) - EPOCH).total_seconds() // (window * 60))
        want_sum += 1.0 + 0.001 * (w % 997)
    got = list(tr.peaks) + (list(tr.closed_peaks) if tr.closed_month else [])
    # windows of the day only (the first window of the next day is still open)
    return real_windows, len(got) - real_windows, abs(sum(got) - want_sum)


def month_settle():
    """A 30-min interval 23:52 Jan 31 -> 00:22 Feb 1 local, 2 kW: booked month split."""
    entries = _rig.entries_from(lambda t: 1.0, datetime(2026, 1, 30, tzinfo=UTC), 96, 15)
    c = _rig.coord(entries)
    hh, mm = (sys.argv[sys.argv.index("--settle-start") + 1] if "--settle-start" in sys.argv else "23:52").split(":")
    t0 = datetime(2026, 1, 31, int(hh), int(mm), tzinfo=STHLM)
    dt_util.freeze(t0)
    pend = {"when": dt_util.now(), "price": c._get_current_price(), "spot_price": c._current_spot_price(),
            "grid_fee": 0.0, "power": 0.0, "space_power": 1.0, "dhw_power": 0.0}
    c._accumulate_energy(SimpleNamespace(actual_power_kw=2.0), 0.5, pend)
    dt_util.freeze(None)
    jan = c._ledger.months.get("2026-01", {}).get("lines", {}).get("space", {}).get("kwh", 0.0)
    feb = c._ledger.months.get("2026-02", {}).get("lines", {}).get("space", {}).get("kwh", 0.0)
    jan_min = max(0, min(30, (24 * 60) - (int(hh) * 60 + int(mm))))
    want_jan, want_feb = 2.0 * jan_min / 60, 2.0 * (30 - jan_min) / 60
    return jan, feb, abs(feb - want_feb)


print(f"RESULT perturb={'wall' if PERTURB else None}")
tot = 0
for label, day in DAYS.items():
    n15, bad15 = plan_counts(day, 15, False)
    n60, bad60 = plan_counts(day, 60, False)
    _, badfee = plan_counts(day, 15, True)
    w60, d60, s60 = tracker_counts(day, 60)
    w15, d15, s15 = tracker_counts(day, 15)
    print(f"cell day={label}: steps={n15} entries15_not_once={bad15} entries60_not_once={bad60} "
          f"fee_steps_wrong={badfee} windows60={w60} metered_minus_real60={d60} sum_err60={s60:.2e} "
          f"windows15={w15} metered_minus_real15={d15} sum_err15={s15:.2e}")
    print(f"RESULT {label}_plan_entries_not_once={bad15 + bad60} count")
    print(f"RESULT {label}_fee_steps_wrong={badfee} count")
    print(f"RESULT {label}_tracker_windows_not_once={abs(d60) + abs(d15)} count")
    tot += bad15 + bad60 + badfee + abs(d60) + abs(d15)
jan, feb, err = month_settle()
print(f"month_boundary settlement (2 kW, 0.5 h interval): booked jan={jan:.4f} kWh feb={feb:.4f} kWh")
print(f"RESULT month_boundary_settle_misbooked_kwh={err:.4f} kWh")
print(f"RESULT total_not_once={tot} count")
_rig.footer()
