"""h1q.py with 2 % of the samples read 1.4 times too high (meter spikes): python3 h1q_spike.py
median+contradiction (production), median alone (take-out). Same simulated stores as h1.py: noise 2 %, load-limited
with probability q, draw uniform 0.45-0.9 P. Null: seeds split in halves."""
import numpy as np
TOL, OVER = 0.15, 2
def rules(d, cfg):
    m = float(np.median(d)); contradicted = (d > (1 + TOL) * m).sum() >= OVER; k = float(np.sort(d)[-OVER])
    band = lambda v: cfg if v is None or v >= (1 - TOL) * cfg else v
    return {"production": band(None if contradicted else m), "median only": band(m), "second largest": band(k)}
print("q\tcfg/P\trule\tlow>10%\thigh>10%\tmean|err|%\tnull(half diff)")
tot = {}
for q in (0, .2, .4, .6, .8):
    for f in (1.0, 1.3, 1.6):
        e = {}
        for n in (12, 18, 24, 36, 48):
            for s in range(400):
                r = np.random.default_rng([s, n, int(q * 10)])
                lim = r.random(n) < q
                d = np.where(lim, r.uniform(.45, .9, n), 1.0) * (1 + .02 * r.standard_normal(n)); d = np.where(r.random(n) < .02, d * 1.4, d)
                for k, v in rules(d, f).items(): e.setdefault(k, []).append(v - 1.0)
        for k, v in e.items():
            v = np.array(v); a = np.abs(v); tot.setdefault(k, []).append(v)
            print(f"{q}\t{f}\t{k}\t{(v<-.1).mean():.3f}\t{(v>.1).mean():.3f}\t{100*a.mean():.1f}\t{100*abs(a[::2].mean()-a[1::2].mean()):.2f}")
for k, v in tot.items():
    v = np.concatenate(v); print(f"RESULT {k}: low {100*(v<-.1).mean():.1f} % high {100*(v>.1).mean():.1f} % mean|err| {100*np.abs(v).mean():.2f} %")
