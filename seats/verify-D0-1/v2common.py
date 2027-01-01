"""Shared by the verifier's own harnesses (unit verify-D0-1). No measurement of its own.

Builds a house straight from tests/golden.py:make (never the finders' builders) and follows a house in closed loop.
Run every v2_*.py from the root of the tree under test:  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D0-1/v2_X.py
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import contextlib, dataclasses, sys, time, warnings
from datetime import timedelta
from unittest import mock
for _p in ("tests", "tests/hastub", "custom_components"):
    sys.path.insert(0, _p)
import numpy as np
import golden
from profiles import solve_inputs
import heatpump_optimizer.optimizer as om
warnings.filterwarnings("ignore")
DT, DAY = 0.25, 96
T0 = time.process_time()
PL = {"plain": ({}, {}),
      "buf200": ({"mixing_valve_mode": "manual"}, {"buffer_tank_temperature": 32.0}),
      "buf750": ({"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0}, {"buffer_tank_temperature": 32.0})}


def house(price, wx="winter_cold", two=True, dhw=True, plant="plain", hours=24, opt=None, cfg=None, **inkw):
    c, s = PL[plant]
    b = golden.make(two_zone=two, dhw=dhw, price_profile=price, weather_profile=wx, hours=hours,
                    state_overrides=s, config_overrides={**c, **(cfg or {})}, opt_overrides=opt)
    inp = solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
                       precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START, **inkw)
    return b["optimizer"], inp


def score(r):
    x = getattr(r, "_ranked_dhw_breach_cost", None)
    return float(r.objective_value) + float(r.dhw_breach_cost if x is None else x)


def loop(mk, arm=contextlib.nullcontext, days=2, every=2, post=None):
    """Follow the house under re-planning; day 1 settles, later days score. SEK/day, K*h, starts/day, end states."""
    opt, inp0 = mk()
    st = inp0.state
    fc = {f.name: np.asarray(getattr(inp0.forecast, f.name), float) for f in dataclasses.fields(inp0.forecast)
          if isinstance(getattr(inp0.forecast, f.name), np.ndarray)}
    paid, tot, rooms, tank, under, over, marks, prev = [], [], [], [], 0.0, 0.0, [], 0.0
    starts = 0
    for k in range(0, days * DAY, every):
        roll = {q: np.roll(v, -k) for q, v in fc.items()}
        now = golden.START + timedelta(hours=k * DT)
        st = dataclasses.replace(st, outdoor_temperature=float(roll["outdoor_temps"][0]))
        inp = dataclasses.replace(inp0, state=st, start_time=now, forecast=dataclasses.replace(inp0.forecast, **roll))
        seen = []
        real = om._played_plan

        def rec(o, *a, **kw):
            seen.append(np.asarray(a[3], float))
            return real(o, *a, **kw)
        with arm(), mock.patch.object(om, "_played_plan", rec):
            r = opt.optimize(inputs=inp)
        s = np.asarray(r.power_schedule, float)
        d = np.zeros(len(s)) if not r.dhw_power_schedule else np.asarray(r.dhw_power_schedule, float)
        draws = seen[-1] if seen else np.zeros(len(s))
        if post is not None:
            d = post(opt, inp, r, s, d, draws)
        if k == DAY:
            marks.append(st)
        w = om.WeatherSeries(**{q: roll[q][:every] for q in ("outdoor_temps", "wind_speeds", "precipitation", "solar_radiation")})
        trail = om.WalkTrail()
        t = opt.model.simulate_trajectory_with_dhw(
            initial_state=st, space_power_schedule=s[:every], dhw_power_schedule=d[:every], weather=w, dt_hours=DT,
            dhw_draw_rates=draws[:every], step_hours=np.array([(now.hour + now.minute / 60 + i * DT) % 24 for i in range(every)]), trail=trail)
        lo, hi = opt.config.get_temp_bounds(now.hour + now.minute / 60, now)
        for i in range(every):
            p = s[i] + d[i]
            if k >= DAY:
                starts += int(p > .05 and prev <= .05)
                paid.append(p * roll["prices"][i] * DT); tot.append(p)
            prev = p
        if k >= DAY:
            zs = (t[2], t[3]) if opt.model.params.several_zones else (t[0],)
            for z in zs:
                z = np.asarray(z[1:], float)
                under += float(np.maximum(lo - z, 0).sum() * DT); over += float(np.maximum(z - hi, 0).sum() * DT)
                rooms.append(float(z.mean()))
            tank += [float(x) for x in t[4][1:every + 1]]
        e, since = trail.states[-1], st.dhw_hours_since_legionella
        st = dataclasses.replace(e, dhw_hours_since_legionella=None if since is None else min(since + every * DT, 60.0),
                                 dhw_charge_under_way=bool(d[every - 1] > 0))
    n = days - 1
    marks.append(st)
    hr = lambda m: [round(float(getattr(m, q)), 2) for q in ("slab_temperature", "buffer_tank_temperature", "dhw_temperature")]
    hours = np.array(tot).reshape(-1, 4).mean(1) if tot else np.zeros(1)
    return dict(paid=sum(paid) / n, kwh=sum(tot) * DT / n, room=float(np.mean(rooms)), under=under / n, over=over / n, starts=starts / n,
                tank_min=min(tank), peak3=float(np.mean(np.sort(hours)[-3:])), ends=[hr(m) for m in marks], price=float(np.mean(fc["prices"])))


def tail():
    print(f"RESULT thread_factor={(time.process_time()) / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}", flush=True)
