"""M4 capacity-peak-once: the capacity tariff charges the monthly peak exactly once.

Metric (one line): per price_shape, ratio = peak_cost(plan) / delta_bill, where
peak_cost is `tariff.peak_cost` on the `PeakBilling` the real
`HeatPumpOptimizer._peak_billing` builds from the coordinator's `_tariff_fields`
(marginal price price/k, threshold `PeakTracker.threshold_kw`), and delta_bill is
(billed_peak_kw after - before) x price_per_kw on a copy of the real `PeakTracker`
fed the same plan through `observe`. Plan: today 12:00-24:00, 8 cheapest quarters of
the shape at 6 kW, else 2 kW, baseline 1 kW; history: one-hour peaks of 5.0, 4.5, 4.0 kW
on Jan 3, 5, 8; k=3, 60 SEK/kW, hourly windows, distinct_days per arm.
Arms: today_peak=none (today's morning metered at 1 kW) vs today_peak=6kW (today's
morning already holds a 6 kW billed window); distinct_days True (default, catalog) and False.
Count key: SEK the published/solved peak_cost charges vs SEK the tracker's bill moves.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/capacity_once.py [--perturb today]
Expected if the peak is charged exactly once: ratio = 1 (tol 1e-9) in every
distinct_days=True cell. Perturbation --perturb today: threshold_kw for the plan
is raised to max(k-th peak, today's recorded peak) (charging today's windows only
above what today already bills) -> today_peak=6kW ratio must move to 1.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _rig  # noqa: E402
from _rig import np, datetime, timedelta, STHLM, UTC, PROFILES  # noqa: E402
import profiles  # noqa: E402
import heatpump_optimizer.coordinator as C  # noqa: E402
from heatpump_optimizer.tariff import CapacityTariff, PeakTracker, peak_cost  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402

PERTURB = "--perturb" in sys.argv
TODAY = datetime(2026, 1, 14, tzinfo=STHLM)
START = TODAY.replace(hour=12)
N = 48
DT = 0.25


def history(tariff, today_kw):
    tr = PeakTracker()
    for day, kw in ((3, 5.0), (5, 4.5), (8, 4.0)):
        t0 = datetime(2026, 1, day, 9, tzinfo=STHLM)
        for m in range(0, 61, 5):
            tr.observe(t0 + timedelta(minutes=m), kw if m < 60 else 0.5, tariff)
    t0 = TODAY.replace(hour=6)
    for m in range(0, 6 * 60, 5):  # today 06:00-12:00
        kw = today_kw if m < 60 else 1.0
        tr.observe(t0 + timedelta(minutes=m), kw, tariff)
    return tr


def plan_for(profile):
    p = profiles.prices(profile, TODAY.replace(tzinfo=None))[48:96]
    cheap = np.argsort(p, kind="stable")[:8]
    pw = np.full(N, 2.0)
    pw[cheap] = 6.0
    return pw


def cell(profile, today_kw, distinct):
    tariff = CapacityTariff(enabled=True, price_per_kw=60.0, peaks_averaged=3,
                            window_minutes=60, distinct_days=distinct)
    tr = history(tariff, today_kw)
    thr = tr.threshold_kw(tariff)
    if PERTURB:
        today_key = TODAY.date().isoformat()
        today_best = max([kw for kw, d in zip(tr.peaks, tr.peak_days) if d == today_key] or [0.0])
        thr = max(thr, today_best) if distinct else thr
    fields = C._tariff_fields(tariff, thr)
    cfg = OptimizationConfig(**fields, baseline_load_kw=[1.0] * N)
    opt = HeatPumpOptimizer(ThermalModel(ThermalParameters()), cfg)
    bill = opt._peak_billing(N, DT, START)
    pw = plan_for(profile)
    charged = peak_cost(pw, cfg.baseline_load_array(N), bill)
    before = tr.billed_peak_kw(tariff) * tariff.price_per_kw
    after_tr = PeakTracker.from_dict(tr.as_dict())
    for i in range(N):
        for m in range(0, 15, 5):
            after_tr.observe(START + timedelta(minutes=15 * i + m), float(pw[i] + 1.0), tariff)
    after_tr.observe(START + timedelta(minutes=15 * N), 0.5, tariff)  # closes the last window (next day)
    after = after_tr.billed_peak_kw(tariff) * tariff.price_per_kw
    delta = after - before
    return charged, delta, thr


print(f"RESULT perturb={'today' if PERTURB else None}")
for distinct in (True, False):
    for today_kw in (1.0, 6.0):
        ratios = []
        for prof in PROFILES:
            ch, de, thr = cell(prof, today_kw, distinct)
            r = ch / de if de > 1e-12 else float("nan")
            ratios.append(r)
            print(f"distinct_days={distinct} today_peak={today_kw}kW price_shape={prof}: threshold={thr:.2f} "
                  f"peak_cost={ch:.3f} SEK delta_bill={de:.3f} SEK ratio={r:.4f}")
        rs = np.array(ratios)
        tag = f"distinct{int(distinct)}_today{int(today_kw)}"
        print(f"RESULT {tag}_ratio_range=[{np.nanmin(rs):.4f},{np.nanmax(rs):.4f}] ratio")
        print(f"RESULT {tag}_cells_off_by_1e-9={int(np.sum(np.abs(rs - 1) > 1e-9))} of {rs.size}")

# Ledger: the month's capacity line equals billed_peak x price once, however many
# settlements restate it (`_roll_month` -> `Ledger.book_capacity`), across a month change.
def ledger_check(profile):
    c = _rig.coord([], peak_tariff_enabled=True, peak_tariff_price_per_kw=60.0,
                   peak_tariff_peaks_averaged=3, peak_tariff_window_minutes=60)
    tariff = c._capacity_tariff()
    p = profiles.prices(profile, TODAY.replace(tzinfo=None))
    t = datetime(2026, 1, 30, tzinfo=STHLM)
    settles = 0
    while t < datetime(2026, 2, 2, tzinfo=STHLM):
        q = (t.hour * 60 + t.minute) // 15
        kw = 6.0 if p[q] <= np.percentile(p, 10) else 1.5
        c._peak_tracker.observe(t, kw, tariff)
        if t.minute % 30 == 5:
            c._roll_month(t)
            settles += 1
        t += timedelta(minutes=5)
    errs = []
    for month, peaks in (("2026-01", c._peak_tracker.closed_peaks), ("2026-02", c._peak_tracker.peaks)):
        line = c._ledger.months.get(month, {}).get("lines", {}).get("capacity", {}).get("sek", float("nan"))
        top = sorted(peaks, reverse=True)[:3]
        errs.append(abs(line - 60.0 * sum(top) / len(top)))
    return settles, max(errs)


worst = 0.0
for prof in PROFILES:
    n, e = ledger_check(prof)
    worst = e if (e != e or worst != worst) else max(worst, e)
    print(f"ledger price_shape={prof}: settlements={n} max|capacity line - billed x price|={e:.3e} SEK")
print(f"RESULT ledger_capacity_line_err={worst:.3e} SEK")
_rig.footer()
