"""Production DrawRange+solve_band vs 'second-largest store sample'. argv: ordinary ceiling-written samples/week, store samples/week, seeds."""
import sys, numpy as np
from types import SimpleNamespace
from custom_components.heatpump_optimizer import draw_range as dr
ORD, PROBE, SEEDS = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
CAP = SimpleNamespace(plan_writes_power=lambda: False); T0 = 1.7e9
class Second(dr.DrawRange):
    def learned_max_kw(self, now_s):
        t = self.ceiling_since()
        if len(self.ceiling) < dr.CEILING_MIN_SAMPLES or not 0 <= now_s - t <= dr.CEILING_LAPSE_DAYS*86400: return None
        return float(sorted(d for d, *_ in self.ceiling)[-2])
    def _overdrawn(self, *a): pass
def stream(seed, P, lo, hi, p14, p3, weeks):
    r = np.random.default_rng([seed, int(lo*100), weeks, int(p14*100), int(p3*100)])
    def one():
        v = P*r.uniform(lo, hi)*(1+.02*r.standard_normal()); u = r.random()
        return v*(1.4 if u < p14 else 3.0 if u < p14+p3 else 1.0)
    out = []
    for w in range(weeks):
        kinds = ["p"]*PROBE + ["o"]*ORD
        r.shuffle(kinds)
        for i, k in enumerate(kinds): out.append((k, float(one()), T0 + 7*86400*(w + i/len(kinds))))
    return out
def run(cls, s, P, f):
    d = cls()
    for k, v, t in s:
        if k == "p": d.observe_ceiling(v, t)
        else: d.observe(v, v, .2*P, f*P, (50.0, 50.0))
    now = s[-1][2]
    params = SimpleNamespace(min_electrical_power=.2*P, max_electrical_power=f*P)
    b = dr.solve_band(d, params, CAP, now)
    return b.max_kw, d.learned_max_kw(now)
acc = {}
for P in (3., 5., 8.):
  for lo, hi in ((.45,.9),(.6,1.),(.3,.6)):
    for sp, p14, p3 in (("none",0,0),("2%x1.4",.02,0),("2%x3",0,.02)):
      for weeks in (1,2,6):
        for seed in range(SEEDS):
            s = stream(seed, P, lo, hi, p14, p3, weeks)
            for f in (1.0, 1.3):
                for name, cls in (("prod", dr.DrawRange), ("second", Second)):
                    eff, raw = run(cls, s, P, f)
                    acc.setdefault((f"{int(lo*100)}-{int(hi*100)}", sp, weeks, f, name), []).append((eff/P-1, np.nan if raw is None else raw/P-1, seed % 2, P))
print("draw\tspike\twk\tcfg\trule\teff_low%\teff_high%\teff_mae%\trefuse%\traw_low%\traw_high%\traw_mae%\tnull_halves_mae_pp")
pool = {}
for k, v in acc.items():
    a = np.array(v); e, raw, h = a[:,0], a[:,1], a[:,2]
    g = raw[~np.isnan(raw)]
    fm = lambda x: "-" if not len(g) else f"{x:.1f}"
    print(*k, f"{100*(e<-.1).mean():.1f}", f"{100*(e>.1).mean():.1f}", f"{100*abs(e).mean():.1f}", f"{100*np.isnan(raw).mean():.1f}",
          fm(100*(g<-.1).mean() if len(g) else 0), fm(100*(g>.1).mean() if len(g) else 0), fm(100*abs(g).mean() if len(g) else 0),
          f"{100*abs(abs(e[h==0]).mean()-abs(e[h==1]).mean()):.2f}", sep="\t")
    pool.setdefault(k[4], []).extend(v)
for n, v in pool.items():
    a = np.array(v); e = a[:,0]; h = a[:,2]
    print(f"POOL {n}: eff low {100*(e<-.1).mean():.1f} high {100*(e>.1).mean():.1f} mae {100*abs(e).mean():.2f} | halves {100*abs(e[h==0]).mean():.2f}/{100*abs(e[h==1]).mean():.2f} | refuse {100*np.isnan(a[:,1]).mean():.1f} | mae by P " + " ".join(f"{100*abs(e[a[:,3]==P]).mean():.2f}" for P in (3,5,8)))
