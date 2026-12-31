"""Second reviewer: the first review's demand-error table for sites with little daily swing. python3 lowswing.py live|none <draws> > out.json
Same seeds on both trees; ages as in the first review. The first two are its 'usual' weather with a smaller swing, nothing else changed."""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import row1 as r1, numpy as np
from datetime import datetime, timezone
H = r1.H; m, n = sys.argv[1], int(sys.argv[2]); hass, coord = r1.build(m); f = lambda w, r: coord._thermal_model.effective_heat_loss_coefficient(1.0, float(w), float(r)); out = {}
for amp in (0.0, 1.0, 2.0):
    for age in (1, 6, 12, 24, 72):
        rng = np.random.default_rng(9000 + age); err, short = [], []
        for _ in range(n):
            h0 = int(rng.integers(24)); start = datetime(2026, 1, 5, tzinfo=timezone.utc) + h0 * H; t, w, r = r1.weather(rng, 48 + age + 26, 4.0, amp, 4.5, 72.0, h0)
            coord._weather_forecast = r1.rows(start, list(zip(t[:48], w[:48], r[:48]))); coord._solar_radiation_forecast = []; i0 = 47 + age; now = start + i0 * H
            r1.cycle(hass, coord, start + 47 * H, t[47], m); r1.cycle(hass, coord, now, t[i0], m); s = r1.series(coord, now); hrs = [i0 + i // 4 for i in range(96)]
            tr = np.array([f(w[h], r[h]) * (20 - t[h]) for h in hrs]); pl = np.array([f(a, b) * (20 - c) for c, a, b in zip(s[0], s[1], s[2])])
            err.append(float((pl.mean() - tr.mean()) / tr.mean())); short.append(float(max(0, (tr - pl).reshape(4, 24).mean(1).max()) / tr.mean()))
        out[f"swing {amp:g} C either way | {m} | {age} h"] = {"err": err, "short": short}
print(json.dumps(out))
