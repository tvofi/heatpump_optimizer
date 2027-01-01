#!/usr/bin/env python3
"""D6-s3: physical and outcome sentences of en.json, decided by driving the model or the solver.

Metric: 1 when the delivered numbers go the way the sentence says, else 0 (RESULT holds[<unit index>]).
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/physics.py
Expected (exact): see physics.log. Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B3, 4 cores, Linux.
Perturbation: the null arm of each line (equal parameters, or flat prices for the solves) removes the difference.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import dataclasses, importlib, sys, traceback
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace as N
sys.path[:0] = [".", "custom_components", "tests"]
import harness  # noqa: E402,F401
import numpy as np  # noqa: E402
import golden  # noqa: E402
M = lambda n: importlib.import_module("custom_components.heatpump_optimizer." + n)
T = M("thermal_model")


def room(hours=24, out=-5.0, kw=0.0, two=False, **params):
    p = T.ThermalParameters(**{"two_zone_enabled": two, **params})
    n = int(hours * 4)
    s = T.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out, upper_floor_temperature=21.0, lower_floor_temperature=18.0 if two else 21.0)
    for _ in range(n): s = T.ThermalModel(p).simulate_step(s, kw, out, dt_hours=0.25)
    return s


def mass():
    a, b = room(room_thermal_mass=3.0).room_temperature, room(room_thermal_mass=12.0).room_temperature
    return b > a, f"unheated day at -5 C from 21 C: mass 3 -> {a:.2f} C, 12 -> {b:.2f} C"


def loss():
    a, b = room(heat_loss_coefficient=0.1).room_temperature, room(heat_loss_coefficient=0.3).room_temperature
    return a > b, f"unheated day: 0.1 kW/K -> {a:.2f} C, 0.3 kW/K -> {b:.2f} C"


def zones():
    f = lambda k: (lambda s: s.upper_floor_temperature - s.lower_floor_temperature)(room(6, two=True, inter_zone_transfer=k))
    a, b = f(0.1), f(1.0)
    return abs(b) < abs(a), f"floor difference after 6 h: transfer 0.1 -> {a:.2f} K, 1.0 -> {b:.2f} K"


def sun():
    m = lambda k: T.ThermalModel(T.ThermalParameters(solar_orientation_factor=k)).compute_solar_gain(500.0)
    r = [float(np.sum(m(k))) for k in (1.0, 0.5)]
    return r[0] > r[1] > 0, f"gain at 500 W/m2: factor 1.0 -> {r[0]:.2f} kW, 0.5 -> {r[1]:.2f} kW"


def mold():
    f = T.mold_safe_room_floor; r = [f(20.0, 50.0, -10.0, k) for k in (0.65, 0.75, 0.85)]
    c = M("const")
    return r[0] > r[1] > r[2] and c.DEFAULT_THERMAL_BRIDGE_FRSI == 0.75, f"room floor by fRsi 0.65/0.75/0.85: {[round(x, 2) for x in r]}; limit {c.MOLD_SURFACE_RH_LIMIT}"


def snow():
    f = M("coordinator")._liquid_fraction
    r, s = f(np.array([2.0]), np.array([0.0])), f(np.array([2.0]), np.array([2.0]))
    return float(r[0]) == 1.0 and float(s[0]) < 0.5, f"liquid fraction: rain {float(r[0])}, snow {float(s[0]):.2f}"


def draw():
    m = T.ThermalModel(T.ThermalParameters(dhw_enabled=True)); n = 48
    f = lambda l: m.simulate_dhw_only(35.0, np.full(n, 3.0), np.zeros(n), np.full(n, l))
    a, b = f(0.0), f(1.5); hit = lambda x: int(np.argmax(x >= 55.0)) if (x >= 55.0).any() else n
    return hit(a) < hit(b), f"steps to 55 C: no draw {hit(a)}, 1.5 kW draw {hit(b)}"


def cool():
    f = lambda r: T.ThermalModel(T.ThermalParameters(dhw_enabled=True, dhw_cooling_rate=r)).simulate_dhw_only(55.0, np.zeros(48), np.zeros(48), np.zeros(48))[-1]
    a, b = float(f(0.1)), float(f(1.0))
    return a > b, f"12 h standby from 55 C: 0.1 C/h -> {a:.1f} C, 1.0 C/h -> {b:.1f} C"


def scale():
    a, b = room(house_heat_loss_scale=1.0).room_temperature, room(house_heat_loss_scale=1.3).room_temperature
    return a != b, f"learned scale 1.0 -> {a:.2f} C, 1.3 -> {b:.2f} C after one day on the same entered values"


def _day(extra=0.0, scale=1.0, two=False, hours=24):
    m = T.ThermalModel(T.ThermalParameters(two_zone_enabled=two, house_heat_loss_scale=scale))
    s = T.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=-5.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0)
    for _ in range(hours * 4): s = m.simulate_step(s, 1.0, -5.0, dt_hours=0.25, room_heat_kw=(extra, 0.0) if extra else None)
    return s


def stove():
    """The loss scale that explains a day with 0.5 kW of heat the model is not told of."""
    want = _day(extra=0.5).room_temperature; lo, hi = 0.2, 2.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _day(scale=mid).room_temperature > want else (lo, mid)
    null = _day().room_temperature
    return lo < 0.99, f"true scale 1.0, scale that fits the day {lo:.2f} (room {want:.2f} C against {null:.2f} C without the stove)"


def drift():
    g = [abs(_day(two=True, scale=1.2, hours=h).lower_floor_temperature - _day(two=True, hours=h).lower_floor_temperature) for h in (6, 24, 72)]
    return g[0] < g[1] < g[2], f"modelled against a 20 % leakier lower floor after 6/24/72 h: {[round(x, 2) for x in g]} K apart"


def solve(price="winter_typical", climate="winter_mild", **opt):
    from datetime import datetime
    c = golden.make(dhw=False, price_profile=price, weather_profile=climate, opt_overrides=opt); start = getattr(golden, "START", datetime(2026, 1, 15))
    r = c["optimizer"].optimize(inputs=golden.solve_inputs(initial_state=c["state"], prices=c["prices"], outdoor_temps=c["outdoor"], wind_speeds=c["wind"],
        precipitation=c["rain"], solar_radiation=c["solar"], start_time=start))
    t = next(getattr(r, n) for n in ("room_temp_trajectory", "temperature_trajectory", "room_temperature_trajectory") if hasattr(r, n))
    return np.asarray(t, float), r, start


def _dev(w, price, climate):
    t, r, _ = solve(price, climate, comfort_weight=w, comfort_temp_day=21.0, comfort_temp_night=21.0)
    t = t[12:]  # past the first three hours, which the shared start state decides
    return round(float(np.abs(t - 21.0).mean()), 2), round(float(t.max() - t.min()), 2), round(float(r.predicted_cost), 1)


def weight():
    """Three weights over ten price and climate cells: mean distance from a constant 21 C target, and swing."""
    cells = [(p, c) for p in ("winter_typical", "winter_extreme", "winter_moderate", "shoulder", "flat") for c in ("winter_mild", "shoulder")]
    keys = [(w, *c) for c in cells for w in (5.0, 10.0, 20.0)]
    with ProcessPoolExecutor(4) as ex: r = dict(zip(keys, ex.map(_dev, *zip(*keys))))
    for c in cells: print("   ", c, {int(w): r[(w, *c)] for w in (5.0, 10.0, 20.0)})
    m = [float(np.mean([r[(w, *c)][0] for c in cells])) for w in (5.0, 10.0, 20.0)]
    return m[0] > m[1] > m[2], f"mean |room - 21 C| over {len(cells)} cells by weight 5/10/20: {[round(x, 3) for x in m]}"


def evening():
    t, _, start = solve(comfort_temp_day=21.0, comfort_temp_night=19.0, day_start_hour=6, day_end_hour=22)
    u, _, _ = solve(comfort_temp_day=21.0, comfort_temp_night=21.0, day_start_hour=6, day_end_hour=22)
    i = int(((22 - start.hour - start.minute / 60) % 24) * 4); i = min(i, len(t) - 2)
    return t[i] < u[i] - 0.05, f"room at 22:00 with a 19 C night {t[i]:.2f} C, with a 21 C night {u[i]:.2f} C"


CHECKS = {3791: mass, 3796: loss, 3811: zones, 547: sun, 1326: mold, 2371: snow, 3217: draw, 589: cool, 1702: scale, 3484: stove, 3276: drift, 509: weight, 437: evening}
if __name__ == "__main__":
    for k, f in CHECKS.items():
        try: ok, got = f(); print(f"RESULT holds[{k}]={int(ok)} flag  {got}", flush=True)
        except Exception as e: print("ERROR", k, type(e).__name__, str(e)[:300], [(x.name, x.lineno) for x in traceback.extract_tb(e.__traceback__)][-3:], flush=True)
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
