"""A house updated from v12.0.0 with the loss it learned there. upd2.py before <file> <days> | after <file> <days>
before, on v12.0.0: the loss learner starts at 1.0 and learns by that version's own fold in a house whose emitters give what they are sized for.
after, on the tree under test: the same house goes on from the state, the loss and the sample count that were stored.
Dark hours only teach (16:00 to 08:00). A plan every 3 h. kWh and cost count what the tank could take.
valve M: the owner set the curve right for the real emitters. valve W: the valve holds the flow the plan writes."""
import os, sys, time, datetime, json
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests/hastub"), os.path.join(os.getcwd(), "tests")]
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np, golden as G
from profiles import solve_inputs
from custom_components.heatpump_optimizer import emitters as E, zone_physics as ZP, fabric_learning as FL
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
F_ = ThermalParameters.__dataclass_fields__
OVER = [None]
real_flow = ZP.nzone_flow_set
ZP.nzone_flow_set = lambda *a, **k: real_flow(*a, **k) if OVER[0] is None else [OVER[0]] * len(a[2])
STATE = ("room_temperature", "slab_temperature", "upper_floor_temperature", "lower_floor_temperature", "buffer_tank_temperature")

def strong(p, s):
    return replace(p, emitter_output=(("house", s),), **({"emitter_evidence": 1.0} if "emitter_evidence" in F_ else {}))

def house(kind, kw, loss, written, tank_max):
    po = {"upper_floor_emitter": None, "lower_floor_emitter": kind, "heat_loss_coefficient": loss, "max_electrical_power": kw, "valve_flow_written": written, "buffer_max_temp": tank_max}
    return G.make(**{**G.SCENARIOS["valve_storage"], "two_zone": False, "param_overrides": po})

def taken(tm, st, kw, new, out, args, top):
    """The draw the tank could take: below kw only where it stands at its top."""
    if kw <= 0 or float(new.buffer_tank_temperature) < top - 0.1:
        return kw
    lo, hi = 0.0, kw
    for _ in range(9):
        mid = (lo + hi) / 2
        if float(tm.simulate_step(st, mid, out, **args).buffer_tank_temperature) >= float(new.buffer_tank_temperature) - 0.02: hi = mid
        else: lo = mid
    return hi

def job(a):
    case, days, was = a; kind, kw, loss, truth, valve, tank_max, mean = case; t0 = time.time(); w = valve in ("W",)
    try:
        b = house(kind, kw, loss, w, tank_max); opt = b["optimizer"]; p = opt.model.params; st = b["state"]; samples = 0
        if was:
            p.house_heat_loss_scale, samples = was["scale"], was["samples"]
            st = replace(st, **{k: v for k, v in was["state"].items() if v is not None})
        t = strong(replace(p, house_heat_loss_scale=1.0), truth); tm = ThermalModel(t); n = len(b["prices"]); prices = np.asarray(b["prices"], float)
        out = mean + 4.0 * np.sin(2 * np.pi * (np.arange(n) / n - 0.3)); z = np.zeros(n); rec, rows, power = [], [], None
        for k in range(days * n):
            i = k % n
            if k % 12 < 1:
                roll = lambda x: np.roll(x, -i)
                r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=roll(prices), outdoor_temps=roll(out), wind_speeds=z, precipitation=z, solar_radiation=z,
                                                     start_time=G.START + datetime.timedelta(minutes=15 * k)))
                power = [float(x) for x in r.power_schedule]
            flow = float(ThermalModel(p if w else t).flow_target_for_indoor(21.5, float(out[i])))
            args = dict(wind_speed=0.0, precipitation=0.0, solar_radiation=0.0, dt_hours=0.25, hour_of_day=(k / 4) % 24)
            OVER[0] = flow; new = tm.simulate_step(st, power[k % 12], float(out[i]), **args); got = taken(tm, st, power[k % 12], new, float(out[i]), args, p.buffer_max_temp); OVER[0] = None
            seen = opt.model.simulate_step(st, got, float(out[i]), **args)
            res = float(new.room_temperature - seen.room_temperature); delta = float(st.room_temperature - out[i]); hour = (k / 4 + G.START.hour) % 24
            if (hour < 8 or hour >= 16) and delta >= FL.HOUSE_LOSS_MIN_DELTA and not FL.loss_residual_rejected(res, "x"):
                more = {"trust": FL.loss_trust(samples, 0.25)} if hasattr(FL, "loss_trust") else {}
                step = FL.fold_house_heat_loss(p.house_heat_loss_scale, p, res, delta, 0.25, **more)
                if step is not None:
                    p.house_heat_loss_scale = float(np.clip(step[1], 0.3, 3.0)); samples += 1
            st = new; rec.append((got / 4, got / 4 * float(prices[i]), float(st.room_temperature), float(st.buffer_tank_temperature), flow))
            if i + 1 >= n:
                d = np.array(rec[-n:]); rows.append(f"{d[:,0].sum():.0f} kWh {d[:,1].sum():.0f} c, room {d[:,2].min():.1f}..{d[:,2].max():.1f}, tank {d[:,3].mean():.0f}, flow {d[:,4].mean():.0f}, loss x{p.house_heat_loss_scale:.2f}")
        left = {"scale": p.house_heat_loss_scale, "samples": samples, "state": {k: (None if getattr(st, k) is None else float(getattr(st, k))) for k in STATE}}
        return case, left, f"{kind[:5]} {kw:.0f} kW {loss} x{truth} valve {valve} tank<= {tank_max:.0f} | " + " | ".join(rows) + f" ({time.time()-t0:.0f}s)"
    except Exception:
        import traceback; return case, None, f"{case} ERR {traceback.format_exc()[-400:]}"

R, F, C = E.EMITTER_RADIATORS, E.EMITTER_FLOOR, E.EMITTER_FAN_CONVECTORS
SETS = {"a": [(R, 5.0, 0.15, 1.0, "M", 55.0, -4.0), (R, 5.0, 0.15, 1.0, "W", 55.0, -4.0), (R, 3.0, 0.2, 1.0, "M", 55.0, -4.0)],
        "b": [(R, 5.0, 0.15, 2.0, "M", 55.0, -4.0), (R, 5.0, 0.15, 2.0, "W", 55.0, -4.0), (C, 5.0, 0.15, 1.0, "M", 55.0, -4.0)]}
if __name__=="__main__":
    what, path, days, name = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    store = json.load(open(path)) if what in ("after",) else {}
    with ProcessPoolExecutor(3) as ex:
        for case, left, row in ex.map(job, [(c, days, store.get(repr(c))) for c in SETS[name]]):
            print(row, flush=True)
            if what in ("before",) and left:
                store[repr(case)] = left; json.dump(store, open(path, "w"))
