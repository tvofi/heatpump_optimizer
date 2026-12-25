"""Why the probe's measured house stays cold: rows.py's plant of `measured` alone, no solver, no plan. usage: balance.py, PYTHONPATH as rows.py
The store is always hotter than the valve asks for, so nothing a plan does could give more. `store cold until h`: the water is held at a temperature that long first."""
import numpy as np
from datetime import datetime
from profiles import weather
KS, UA, LOSS, EXCHANGE = .8, (.09, .24), (.10, .08), .25
def curve(To):  # rows.py: right for the true emitters at 21 C in the whole house, 1 K to spare
    need = max(0., sum(LOSS) * (21 - To) - .2); a, b = 21., 75.
    for _ in range(40):
        m = (a + b) / 2; got = UA[0] * 30 * (max(0., m - 21) / 30) ** 1.3 + UA[1] * KS / (UA[1] + KS) * (m - 21); a, b = (m, b) if got < need else (a, m)
    return a + 1.
def step(up, lo, S, flow, To, dt=1 / 60):
    qu = UA[0] * 30 * (max(0., flow - up) / 30) ** 1.3; ql = UA[1] * max(0., flow - S); fl = KS * (S - lo); e = EXCHANGE * (up - lo)
    return up + dt * (qu + .1 - LOSS[0] * (up - To) - e) / 6, lo + dt * (fl + .1 - LOSS[1] * (lo - To) + e) / 6, S + dt * (ql - fl) / 5
for To in (-6, -2, 2):
    x = (21., 21., 23.)
    for _ in range(400 * 60): x = step(*x, curve(To), To)
    print(f"steady at {To:+d} C: flow {curve(To):.1f}, upper floor {x[0]:.2f}, lower floor {x[1]:.2f}")
ot = np.tile(np.asarray(weather("winter_cold", datetime(2025, 1, 15))[0])[:96], 3) + 10.
for extra, until, water in ((0, 0, 0), (1, 0, 0), (2, 0, 0), (0, 6, 30), (0, 18, 30)):
    x = (21., 21., 23.); under = over = 0.; top = 0.
    for s, To in enumerate(ot):
        f = curve(To) + extra; f = min(f, water) if s / 4 < until else f
        for _ in range(15): x = step(*x, f, To); under += max(0., 20 - min(x[:2])) / 60; over += max(0., max(x[:2]) - 23) / 60; top = max(top, *x[:2])
    print(f"72 h, valve curve +{extra} K, store cold until hour {until}: under 20 C {under:.1f} Kh, over 23 C {over:.1f} Kh, hottest floor {top:.2f}")
