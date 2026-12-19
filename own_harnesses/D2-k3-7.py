"""Own harness, D2-k3-7 (lens 2). From repo root:
OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components HASTUB_TZ=Europe/Stockholm python3 SCR/own/D2-k3-7.py [--perturb]
Metric: plan = today 18:00-24:00, baseline 0.5 kW, heat pump flat 1.5 kW except ONE hour at H kW
(H swept 4..9 kW total); history day peaks 5.0/4.5/4.0 kW (k=3, 100 SEK/kW, distinct_days, hourly) and
today's 08:00 hour already metered at 6.5 kW. ratio = tariff.peak_cost(plan, PeakBilling from
HeatPumpOptimizer._peak_billing with C._tariff_fields(threshold_kw)) / (true bill delta from a copy of
the real PeakTracker fed the plan); ratio counted where delta>0, and SEK charged where delta==0.
--perturb: patch PeakTracker.threshold_kw -> max(k-th, today's recorded day peak).
"""
import os, sys
os.environ.setdefault("HASTUB_TZ", "Europe/Stockholm")
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np
import heatpump_optimizer.coordinator as C
from heatpump_optimizer.tariff import CapacityTariff, PeakTracker, peak_cost
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
TZ = ZoneInfo("Europe/Stockholm")
PERT = "--perturb" in sys.argv
if PERT:
    _orig = PeakTracker.threshold_kw
    def thr(self, tariff):
        base = _orig(self, tariff)
        today = TODAY.date().isoformat()
        t = max([p for p, d in zip(self.peaks, self.peak_days) if d == today] or [0.0])
        return max(base, t)
    PeakTracker.threshold_kw = thr
TODAY = datetime(2026, 2, 10, tzinfo=TZ)
tariff = CapacityTariff(enabled=True, price_per_kw=100.0, peaks_averaged=3, window_minutes=60, distinct_days=True)
tr = PeakTracker()
for day, kw in ((2, 5.0), (4, 4.5), (6, 4.0)):
    for m in range(0, 65, 5):
        tr.observe(datetime(2026, 2, day, 18, tzinfo=TZ) + timedelta(minutes=m), kw if m < 60 else 0.3, tariff)
for m in range(0, 10 * 60, 5):  # today 08:00-18:00
    tr.observe(TODAY.replace(hour=8) + timedelta(minutes=m), 6.5 if m < 60 else 1.0, tariff)
START = TODAY.replace(hour=18); N = 24; BASE = 0.5
thr_kw = tr.threshold_kw(tariff)
cfg = OptimizationConfig(**C._tariff_fields(tariff, thr_kw), baseline_load_kw=[BASE] * N)
bill = HeatPumpOptimizer(ThermalModel(ThermalParameters()), cfg)._peak_billing(N, 0.25, START)
before = tr.billed_peak_kw(tariff) * tariff.price_per_kw
ratios, phantom = [], []
for H in np.arange(4.0, 9.01, 0.5):
    hp = np.full(N, 1.5 - BASE); hp[8:12] = H - BASE
    charged = peak_cost(hp, cfg.baseline_load_array(N), bill)
    t2 = PeakTracker.from_dict(tr.as_dict())
    for i in range(N):
        for m in range(0, 15, 5):
            t2.observe(START + timedelta(minutes=15 * i + m), float(hp[i] + BASE), tariff)
    t2.observe(START + timedelta(minutes=15 * N), 0.3, tariff)
    delta = t2.billed_peak_kw(tariff) * tariff.price_per_kw - before
    if delta > 1e-9:
        ratios.append(charged / delta)
    elif charged > 1e-9:
        phantom.append(charged)
    print(f"H={H:.1f} charged={charged:.2f} delta={delta:.2f}")
print(f"RESULT perturb={PERT} threshold={thr_kw:.2f}")
print(f"RESULT own_ratio_range=[{min(ratios):.4f},{max(ratios):.4f}] cells_off={sum(abs(r-1)>1e-9 for r in ratios)}/{len(ratios)}")
print(f"RESULT own_phantom_cells={len(phantom)} max_phantom_sek={max(phantom or [0]):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
