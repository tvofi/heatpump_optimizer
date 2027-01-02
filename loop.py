"""Closed loop: a real house the plan runs, its loss learned on production's own step, no emitter samples. loop.py <set> [days]
Truth: the emitters' real strength on the first figure (or the nameplate's straight line), the real loss as a factor of the configured one.
valve W: the real valve is set to the flow the believed model writes. valve M: its owner's curve, right for the real emitters."""
import os, sys, time, datetime
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests/hastub"), os.path.join(os.getcwd(), "tests")]
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np, golden as G
from profiles import solve_inputs
from custom_components.heatpump_optimizer import emitters as E, zone_physics as ZP, fabric_learning as FL
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
R, F = E.EMITTER_RADIATORS, E.EMITTER_FLOOR
F_ = ThermalParameters.__dataclass_fields__
OVER = [None]
real_flow = ZP.nzone_flow_set
ZP.nzone_flow_set = lambda *a, **k: real_flow(*a, **k) if OVER[0] is None else [OVER[0]] * len(a[2])

def strong(p, s):
    return replace(p, emitter_output=(("house", s),), **({"emitter_evidence": 1.0} if "emitter_evidence" in F_ else {}))

def rated(p):
    return replace(p, emitter_output=(), **({"emitters_rated": True} if "emitters_rated" in F_ else {"emitter_evidence": 0.0}))

def house(kind, kw, loss, written, tank_max=70.0, outlet=None):
    po = {"upper_floor_emitter": None, "lower_floor_emitter": kind, "heat_loss_coefficient": loss, "max_electrical_power": kw, "valve_flow_written": written,
          "buffer_max_temp": tank_max, "pump_max_outlet_c": outlet}
    return G.make(**{**G.SCENARIOS["valve_storage"], "two_zone": False, "param_overrides": po})

def job(a):
    kind, kw, loss, truth, loss_true, valve, days, scale0, learn, tank_max = a
    t0 = time.time(); w = valve=="W"; b = house(kind, kw, loss, w, tank_max); opt = b["optimizer"]; p = opt.model.params
    p.house_heat_loss_scale = scale0
    t = replace(p, house_heat_loss_scale=loss_true); t = rated(t) if truth=="rated" else strong(t, truth); tm = ThermalModel(t)
    n = len(b["prices"]); st = b["state"]; prices = np.asarray(b["prices"], float)
    out = -8.0 + 4.0 * np.sin(2 * np.pi * (np.arange(n) / n - 0.3)); z = np.zeros(n)
    fresh = lambda: dict(kwh=0.0, cost=0.0, lo=99.0, hi=-99.0, refused=0)
    samples, power, rows, day = 0, None, [], fresh()
    for k in range(days * n):
        i = k % n
        if k % 12 < 1:
            roll = lambda x: np.roll(x, -i)
            r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=roll(prices), outdoor_temps=roll(out), wind_speeds=z, precipitation=z, solar_radiation=z,
                                                 start_time=G.START + datetime.timedelta(minutes=15 * k)))
            power = [float(x) for x in r.power_schedule]
        kw_ = power[k % 12]
        flow = float(ThermalModel(p if w else t).flow_target_for_indoor(21.5, float(out[i])))
        args = dict(wind_speed=0.0, precipitation=0.0, solar_radiation=0.0, dt_hours=0.25, hour_of_day=(k / 4) % 24)
        seen = opt.model.simulate_step(st, kw_, float(out[i]), **args)
        OVER[0] = flow; new = tm.simulate_step(st, kw_, float(out[i]), **args); OVER[0] = None
        res = float(new.room_temperature - seen.room_temperature); delta = float(st.room_temperature - out[i])
        if learn and delta >= FL.HOUSE_LOSS_MIN_DELTA:
            if FL.loss_residual_rejected(res, "x"):
                day["refused"] += 1
            else:
                step = FL.fold_house_heat_loss(p.house_heat_loss_scale, p, res, delta, 0.25, FL.loss_trust(samples, 0.25))
                if step is not None:
                    p.house_heat_loss_scale = float(np.clip(step[1], 0.3, 3.0)); samples += 1
        st = new; day["kwh"] += kw_ / 4; day["cost"] += kw_ / 4 * float(prices[i]); day["lo"] = min(day["lo"], float(st.room_temperature)); day["hi"] = max(day["hi"], float(st.room_temperature))
        if i + 1 >= n:
            rows.append(f"{day['kwh']:.0f}kWh {day['cost']:.0f}c {day['lo']:.1f}..{day['hi']:.1f} loss x{p.house_heat_loss_scale:.2f}" + (f" ref{day['refused']}" if day["refused"] else ""))
            day = fresh()
    return f"{kind[:5]} {kw:.0f}kW {loss} true {truth} loss x{loss_true} valve {valve} tank<= {tank_max:.0f}{'' if learn else ' NOLEARN'} | " + " | ".join(rows) + f" ({time.time()-t0:.0f}s)"

def jobs(w, days):
    sets = {"rad": [(R, tr, 1.0, 70.0) for tr in (1.0, 2.0, 4.0, "rated")],
            "half": [(R, *x, 70.0) for x in ((1.0, 0.5), (1.0, 1.5), (0.5, 0.5), (1.5, 1.5), (2.0, 0.5), (2.0, 1.5))],
            "floor": [(F, tr, 1.0, 70.0) for tr in (0.6, 1.0, 2.0)],
            "tank": [(R, tr, 1.0, 45.0) for tr in (1.0, 2.0)],
            "try": [(R, 2.0, 1.0, 70.0)]}[w]
    for kind, truth, lt, tank in sets:
        for valve in ("M", "W"):
            yield (kind, 5.0, 0.15, truth, lt, valve, days, 1.0, True, tank)

if __name__=="__main__":
    days = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    with ProcessPoolExecutor(3) as ex:
        for row in ex.map(job, list(jobs(sys.argv[1], days))):
            print(row, flush=True)
