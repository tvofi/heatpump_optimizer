# a2 own: production FrequencyMap taught on a nonlinear pump kW=0.012*Hz^1.3+0.1 over 20..90 Hz;
# 200 targets uniform over the evidenced reach; metric: mean 100*(kW(recommend)-target)/target, steady state (no dynamics).
import sys, random
sys.path.insert(0, "custom_components")
from heatpump_optimizer.freq_control import FrequencyMap
kw = lambda hz: 0.012 * hz ** 1.3 + 0.1
m = FrequencyMap()
for _ in range(8):
    for hz in range(20, 91): m.observe(float(hz), kw(hz), 20.0, 90.0)
ev = m._evidenced(20, 90)
lo, hi = ev[0][1], ev[-1][1]
random.seed(1)
errs = []
for _ in range(200):
    t = random.uniform(lo, hi); h = m.recommend(t, 20, 90); errs.append(100 * (kw(h) - t) / t)
print(f"RESULT own_freq_bias_pct={sum(errs)/len(errs):+.2f} over={sum(e>1 for e in errs)}/200 max={max(errs):.1f} min={min(errs):.1f}")
