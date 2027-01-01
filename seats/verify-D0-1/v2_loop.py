"""Verifier's closed loop. METRIC SEK/day the followed house pays, production against an arm, re-planned every 30 min, day 2 and 3 of 3 scored.
Also K*h outside the band, mean room, starts/day, top-3 hour mean kW, end states; adj = bill difference plus the end-store difference at the mean price, COP 3 (slab 0: quoted).
RUN  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D0-1/v2_loop.py {71|72|74|02} PRICE [weather] [plant]   (env CYC: start price of 72, default 1.5; PK: tariff price of 74, default 25; HINGE_ONLY=1: 74 without the extra polish; DHW=1: with hot water)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2common as v, arms
which, price = sys.argv[1:3]
wx = sys.argv[3] if len(sys.argv) > 3 else "winter_cold"
plant = sys.argv[4] if len(sys.argv) > 4 else "plain"
o = {"71": {}, "02": {}, "72": dict(clamp_planned_levels=True, cycling_cost=float(os.environ.get('CYC', 1.5))), "74": dict(peak_price_per_kw=float(os.environ.get('PK', 25)), peak_threshold_kw=5.0, baseline_load_kw=1.5)}[which]
mk = lambda: v.house(price, wx, True, which in ("71", "02") or 'DHW' in os.environ, plant, opt=o)
arm = {"71": arms.cont(), "72": arms.cap(99), "74": arms.hinge(1, 0 if 'HINGE_ONLY' in os.environ else 1), "02": None}[which]
if which == "02":
    # starts ranked on the forecast as the house sees it now: the seam reads the guess, the price order is rolled by the loop's own clock
    now = [0]; base = mk()[1].forecast.prices
    import numpy as np
    def arm():
        a = arms.more_starts(np.roll(np.asarray(base, float), -now[0]))(); now[0] += 2; return a
a = v.loop(mk, days=3); b = v.loop(mk, arm, days=3)
cfgp = mk()[0].model.params
store = lambda q: (q["ends"][1][1] - q["ends"][0][1]) * cfgp.buffer_tank_volume * 1.163e-3 + (q["ends"][1][2] - q["ends"][0][2]) * 300 * 1.163e-3
cr = (store(b) - store(a)) / 3.0 * a["price"] / 2
print("PROD", a); print("ARM ", b)
t = f"{which},{price},{wx},{plant}"
print(f"RESULT realised_gain[{t}]={a['paid'] - b['paid']:+.4f} SEK/day of {a['paid']:.3f} (stores credited {a['paid'] - b['paid'] + cr:+.4f})")
print(f"RESULT d_room[{t}]={b['room'] - a['room']:+.4f} K, under {a['under']:.3f}->{b['under']:.3f} over {a['over']:.3f}->{b['over']:.3f} K*h/day, starts {a['starts']:.1f}->{b['starts']:.1f}, peak3 {a['peak3']:.3f}->{b['peak3']:.3f} kW")
v.tail()
