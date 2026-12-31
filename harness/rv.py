"""Second reviewer's own harness; uses row1.py's build/cycle/series/rows/_ou. From a checkout root: python3 rv.py live|none > out.json
Sites with little or no daily swing, and last days that were unusual or incomplete. Per draw: signed relative error of the planned mean
heat demand over 24 h against the true weather, and the worst 6 h block's shortfall. The same seeds on both trees, so draws pair."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import row1 as r1, numpy as np
from datetime import datetime, timedelta, timezone
H = r1.H; DRAWS = int(os.environ.get("DRAWS", 250))
SITE = {"usual": (4.0, 3.5, 4.5, 72.0), "no swing": (4.0, 0.0, 4.5, 72.0), "no swing, fast weather": (4.0, 0.0, 4.5, 24.0), "swing 1 C": (4.0, 1.0, 4.5, 72.0), "no swing, windy": (7.0, 0.0, 3.5, 72.0)}
def ev(t, w, r, k):
    """An event in the 48 forecast hours; what is written from 48 on is the true weather after them."""
    if k == "storm inside the last day, over at its end": w[26:42] += 10
    if k == "storm all the last day, then over": w[24:48] += 10
    if k == "storm began 6 h before the end and stays": w[42:] += 10
    if k == "cold snap all the last day, then over": t[24:48] -= 10
    if k == "cold front 6 h before the end, stays": t[42:] -= 10
    if k == "warm front 6 h before the end, stays": t[42:] += 8
keep = {"forecast of 12 h": lambda i: i >= 36, "forecast of 30 h": lambda i: i >= 18, "gap of 8 h in the last day": lambda i: not 30 <= i < 38, "gap of 8 h before the last row": lambda i: not 39 <= i < 47}
CASES = [(s, "") for s in SITE] + [("usual", k) for k in ("storm inside the last day, over at its end", "storm all the last day, then over", "storm began 6 h before the end and stays", "cold snap all the last day, then over", "cold front 6 h before the end, stays", "warm front 6 h before the end, stays", *keep)]
out = {}
thermo = sys.argv[1]; hass, coord = r1.build(thermo); f = lambda w, r: coord._thermal_model.effective_heat_loss_coefficient(1.0, float(w), float(r))
for site, k in CASES:
    wm, amp, sd, tau = SITE[site]
    for age in (1, 12, 48):
        rng = np.random.default_rng(77 + age); err, short = [], []
        for _ in range(DRAWS):
            h0 = int(rng.integers(24)); start = datetime(2026, 1, 5, tzinfo=timezone.utc) + h0 * H
            t, w, r = r1.weather(rng, 48 + age + 26, wm, amp, sd, tau, h0); ev(t, w, r, k)
            fc = r1.rows(start, list(zip(t[:48], w[:48], r[:48])))
            coord._weather_forecast = [row for i, row in enumerate(fc) if keep.get(k, lambda i: True)(i)]; coord._solar_radiation_forecast = []
            # a gap before the last row makes that row 9 h wide: the forecast ends that much later
            i0 = 47 + age + (8 if k.startswith("gap of 8 h before") else 0)
            if i0 + 25 > len(t): i0 = len(t) - 25
            r1.cycle(hass, coord, start + 47 * H, t[47], thermo); now = start + i0 * H; r1.cycle(hass, coord, now, t[i0], thermo)
            s = r1.series(coord, now); hrs = [i0 + i // 4 for i in range(96)]
            tr = np.array([f(w[h], r[h]) * (20 - t[h]) for h in hrs]); pl = np.array([f(a, b) * (20 - c) for c, a, b in zip(s[0], s[1], s[2])])
            err.append(float((pl.mean() - tr.mean()) / tr.mean())); short.append(float(max(0, (tr - pl).reshape(4, 24).mean(1).max()) / tr.mean()))
        out[f"{site}{': ' + k if k else ''} | {thermo} | {age} h"] = {"err": err, "short": short}
print(json.dumps(out))
