"""verify-D14-2 / D14-s3-71 reach (own harness): how often and by how much the frozen receipt misses, 3 peaks on 3 days (the default) and 1 peak, 60 min, 45/kW.
Metric: (statement after the month's last window closes - statement the receipt froze) * 45, over seeded simulated 30-minute months, real PeakTracker.
Run: cd <audit tree>; PYTHONPATH=tests/hastub python3 $HOME/verify-D14-2/v_receipt_mc.py
Loads are assumptions, named in the output: `evening` peaks 17-21; `night` also runs a 3-7 kW charge 22-02 on 60 % of nights."""
import os; os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys, pathlib, statistics as st, time
from datetime import datetime, timedelta
from concurrent.futures import ProcessPoolExecutor
R = pathlib.Path.cwd(); sys.path[:0] = [str(R / x) for x in ("tests/hastub", "tests", "custom_components")]
import numpy as np
from heatpump_optimizer.tariff import CapacityTariff, PeakTracker
def run(a):
    kind, seed, n, top = a; g = np.random.default_rng(seed); T = CapacityTariff(enabled=True, price_per_kw=45.0, peaks_averaged=top); out = []
    for _ in range(n):
        p = PeakTracker(); t = datetime(2026, 1, 1, 0, 15)
        for d in range(31):
            day = g.gamma(2, 0.35, 48) + 0.5 + 1.5 * (g.random(48) < .5); day[34:42] += g.uniform(1, 4)
            if kind == "night" and g.random() < .6: day[[44, 45, 46, 47, 0, 1, 2, 3]] += g.uniform(3, 7)
            for k in range(48): p.observe(t, float(day[k]), T); t += timedelta(minutes=30)
        froze = p.billed_peak_kw(T); p.observe(t, 1.0, T); out.append((dict(p.billing_statements(T))["2026-01"] - froze) * 45)
    return f'{kind} peaks_averaged={top}', out
if __name__ == "__main__":
    J = [(k, s, 40, top) for top in (3, 1) for k in ("evening", "night") for s in range(13, 23)]; o = {}
    with ProcessPoolExecutor(3) as ex:
        for k, v in ex.map(run, J): o.setdefault(k, []).extend(v)
    for k, v in o.items():
        m = [x for x in v if x > 0.005]
        print(f"RESULT {k}: months={len(v)} wrong={len(m)} share={len(m) / len(v):.3f} median_gap={st.median(m) if m else 0:.1f} max_gap={max(v):.1f} SEK")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0 (counts only)")
