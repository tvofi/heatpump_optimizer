"""The reviewer's own plant against power_loop.step, no solver: which level is handed to a solve, and is it what the pump draws?

Pump: an inverter (or fixed steps) whose speed integrates target minus water, a stop over its set-point, a start under it, a start
programme, a defrost with or without a dip on a flag, a water node over a house loop. Meter: its own report interval, lag, offset
(whole house), gaps. Planner stand-in: asks ASK kW, or the level where the loop hands one over, every CYCLE minutes.
Run: PYTHONPATH=tests/hastub:custom_components python3 plant_loop.py   (from the repository root)
"""
import math, sys
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["custom_components", "tests/hastub", "tests"]
from heatpump_optimizer import power_loop as pl
from heatpump_optimizer.inputs import SetpointGrid

T0 = datetime(2026, 1, 15, tzinfo=timezone.utc)


def run(name, ask=1.0, step_k=1.0, lo=0.6, hi=6.0, hyst=None, hours=24, cycle=30, steps=None, defrost=None, flag=False, meter=1, stale=None, gap=None,
        house=0.0, house_swing=0.0, restart=None, kill=None, ua=0.9, emit=21.0, cw=0.25, ki=0.05, adopt=True, sensor=1.0, droop=0.0):
    st, water, s, runs, sp, seen, plan, level_in_force = pl.LoopState(), 27.0, 0.0, False, 35.0, None, ask, None
    start, df_until, was = None, -1, None
    out = {"given": 0, "stopped": 0, "off": 0, "worst": 0.0, "max": 0.0, "kwh": 0.0, "booked": 0.0, "levels": [], "pushed": 0, "up": 0, "push_kw": 0.0}
    last_kw, last_at, hist = 0.0, None, []
    for m in range(hours * 60):
        now = T0 + timedelta(minutes=m)
        # the pump, one minute in six parts
        kw = 0.0
        for _ in range(6):
            if runs and (water > sp + 2.0 or (kill and kill[0] <= m < kill[1])):
                runs, s = False, 0.0
            elif not runs and water < sp - 4.0 and not (kill and kill[0] <= m < kill[1]):
                runs, start, s = True, m, 2.0
            if runs:
                if m - start < 4:
                    s = 2.5
                elif df_until > m:
                    s = 0.4
                else:
                    s = min(max(s + ki * (sp - water) * 10 / 6, lo), hi)
            d = s if steps is None or not runs else min(steps, key=lambda v: abs(v - s))
            heat = -2.0 if df_until > m and runs else 3.2 * d * (1 - droop * d)
            water += (heat - ua * (water - emit) * 0.6) / cw / 360
            kw += d / 6 if runs else 0.0
        if defrost and runs and m % defrost == defrost - 1 and m - start > 30:
            df_until = m + 5
        # the meter
        total = kw + house + house_swing * (1 + math.sin(m / 17.0)) / 2
        if not (stale and stale[0] <= m < stale[1]) and m % meter == 0:
            last_kw, last_at = round(total, 2), now
        missing = gap and gap[0] <= m < gap[1]
        if restart and m == restart:
            st = pl.LoopState()
        meas = last_kw if last_at else 0.0
        if missing or (flag and df_until > m):
            st.run = None
        else:
            lim = pl.LoopLimits(20.01, 21.0, None, (55.0,))
            p = pl.LoopPass(now, 38.0, 32.0, math.floor(water / sensor + .5) * sensor, plan, lo, meas if meas >= lo / 2 else 0.0, lim,
                            SetpointGrid("°C", step_k, 15.0, 60.0), True, hyst, now - last_at if last_at else None, was)
            if p.aim_kw < hi:
                out_c = pl.step(st, p)
                if out_c != was:
                    pl.wants(st, out_c) and pl.landed(st, out_c, was)
                    was = sp = out_c
            else:
                st.run, sp = None, 55.0
        out["kwh"] += kw / 60
        out["booked"] += plan / 60
        hist.append(kw)
        if m % cycle == cycle - 1:
            lv = st.run_level_kw(now)
            before = plan
            plan = lv if (lv and adopt) else ask
            if lv:
                out["given"] += 1
                out["levels"].append(round(lv, 2))
                mean5 = sum(hist[-5:]) / 5
                out["stopped"] += not runs
                out["off"] += runs and abs(lv - mean5) > 0.2 * mean5
                out["worst"] = max(out["worst"], lv - mean5)
                if runs and plan > mean5 * 1.15:
                    out["pushed"] += 1
                    out["push_kw"] = max(out["push_kw"], plan - mean5)
    lv = out.pop("levels")
    mono = max((b - a for a, b in zip(lv, lv[1:])), default=0)
    print(f"{name:44s} levels {out['given']:3d} first {lv[:1]} max {max(lv, default=0):.2f} climb {mono:+.2f} | while stopped {out['stopped']} off>20% {out['off']} "
          f"worst over draw {out['worst']:+.2f} | kWh {out['kwh']:.1f} booked {out['booked']:.1f}", flush=True)
    return out


if __name__ == "__main__":
    base = dict(ask=1.0)
    for adopt in (True, False):
        print("== plan adopts the level" if adopt else "== plan stays at 1.0 kW (base)")
        b = {**base, "adopt": adopt}
        run("whole degrees", **b)
        run("0.1 K step", step_k=0.1, **b)
        run("half degree", step_k=0.5, **b)
        run("hysteresis read 5 K", hyst=5.0, **b)
        run("fixed steps 1.5/3/4.5", steps=(1.5, 3.0, 4.5), **b)
        run("fixed single step 3", steps=(3.0,), **b)
        run("defrost each 90 min, no flag", defrost=90, **b)
        run("defrost each 45 min, no flag", defrost=45, **b)
        run("defrost each 90 min, flag", defrost=90, flag=True, **b)
        run("killed 10:00-11:00, off at next solve 10:30", kill=(600, 660), **b)
        run("killed 1 min before a solve", kill=(628, 700), **b)
        run("meter each 5 min", meter=5, **b)
        run("meter each 10 min", meter=10, **b)
        run("meter each 30 min", meter=30, **b)
        run("stale from 10:00, pump killed 10:05", stale=(600, 900), kill=(605, 900), **b)
        run("stale from 10:00, pump goes on", stale=(600, 900), **b)
        run("no reading 10:00-12:00", gap=(600, 720), **b)
        run("no reading 2 min, pump stops in it", gap=(617, 619), kill=(617, 618), **b)
        run("whole house +0.8 kW", house=0.8, **b)
        run("whole house +0.8, swing 1.5", house=0.8, house_swing=1.5, **b)
        run("restart 10:20", restart=620, **b)
        run("slow integrator", ki=0.01, **b)
        run("fast integrator", ki=0.3, **b)
        run("big water node", cw=1.0, **b)
        run("ask 2.5", **{**b, "ask": 2.5})
        run("0.1 K water sensor, 1 K step", sensor=0.1, **b)
