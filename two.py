"""Closed loop, two floors behind one valve: a plan anew every 6 h, stepped in a house whose emitters are what they are. two.py <kW> <loss> [days] [pairs]
Truth per floor: f, the first figure; n, the nameplate's share, as a strength on the first figure, with the kind's own bend.
W: the valve holds the flow the plan writes. M: the owner's curve, right for the real emitters. kWh: what the tank could take."""
import os, sys, time, datetime
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests/hastub"), os.path.join(os.getcwd(), "tests")]
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np, golden as G
from profiles import solve_inputs
from custom_components.heatpump_optimizer import emitters as E, zone_physics as ZP
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
R, F, C = E.EMITTER_RADIATORS, E.EMITTER_FLOOR, E.EMITTER_FAN_CONVECTORS
F_ = ThermalParameters.__dataclass_fields__
OVER = [None]
real_flow = ZP.nzone_flow_set
ZP.nzone_flow_set = lambda *a, **k: real_flow(*a, **k) if OVER[0] is None else [OVER[0]] * len(a[2])

def strong(p, up, low):
    return replace(p, emitter_output=(("upper", up), ("lower", low)), **({"emitter_evidence": 1.0} if "emitter_evidence" in F_ else {}))

def plant(pair, kw, loss, written):
    po = {"upper_floor_emitter": pair[0], "lower_floor_emitter": pair[1], "upper_floor_heat_loss": loss / 2, "lower_floor_heat_loss": loss / 2, "heat_loss_coefficient": loss,
          "max_electrical_power": kw, "valve_flow_written": written}
    return G.make(**{**G.SCENARIOS["valve_storage_smart_write"], "two_zone": True, "param_overrides": po})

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
    pair, kw, loss, truth, valve, days = a; t0 = time.time(); w = valve in ("W",)
    try:
        b = plant(pair, kw, loss, w); opt = b["optimizer"]; p = opt.model.params
        rated, first = E.emitter_ends(p); s = [1.0 if c in "f" else rated[k] / first[k] for k, c in enumerate(truth)]
        t = strong(p, *s); tm = ThermalModel(t); n = len(b["prices"]); st = b["state"]; prices = np.asarray(b["prices"], float)
        out = -6.0 + 4.0 * np.sin(2 * np.pi * (np.arange(n) / n - 0.3)); z = np.zeros(n); rec = []; flows = []; prom = []
        for k in range(days * n):
            i = k % n
            if k % 24 < 1:
                roll = lambda x: np.roll(x, -i)
                r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=roll(prices), outdoor_temps=roll(out), wind_speeds=z, precipitation=z, solar_radiation=z,
                                                     start_time=G.START + datetime.timedelta(minutes=15 * k)))
                power = [float(x) for x in r.power_schedule]; prom.append(min(map(float, r.room_temp_trajectory)))
            flow = float(ThermalModel(p if w else t).flow_target_for_indoor(21.5, float(out[i]))); flows.append(flow)
            args = dict(wind_speed=0.0, precipitation=0.0, solar_radiation=0.0, dt_hours=0.25, hour_of_day=(k / 4) % 24)
            OVER[0] = flow; new = tm.simulate_step(st, power[k % 24], float(out[i]), **args); got = taken(tm, st, power[k % 24], new, float(out[i]), args, p.buffer_max_temp); OVER[0] = None
            st = new; rec.append((got / 4, got / 4 * float(prices[i]), float(st.upper_floor_temperature), float(st.lower_floor_temperature)))
        rec = np.array(rec)[(days - 1) * n:]
        return (f"{pair[0][:3]}/{pair[1][:3]} {kw:.0f}kW {loss} true {truth} ({s[0]:.2f},{s[1]:.2f}) valve {valve} | {rec[:,0].sum():5.1f} kWh {rec[:,1].sum():6.1f} c | upper {rec[:,2].min():.2f}..{rec[:,2].max():.2f} "
                f"lower {rec[:,3].min():.2f}..{rec[:,3].max():.2f} | flow {min(flows[-n:]):.0f}..{max(flows[-n:]):.0f} | promised {min(prom[-4:]):.2f} ({time.time()-t0:.0f}s)")
    except Exception:
        import traceback; return f"{pair} {truth} {valve} ERR {traceback.format_exc()[-300:]}"

if __name__=="__main__":
    kw, loss, days = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 2
    pairs = {"RF": (R, F), "FR": (F, R), "RR": (R, R), "FF": (F, F), "CF": (C, F)}
    want = (sys.argv[4] if len(sys.argv) > 4 else "RF,FR,RR,FF").split(",")
    with ProcessPoolExecutor(3) as ex:
        for row in ex.map(job, [(pairs[q], kw, loss, t, v, days) for q in want for t in ("ff", "fn", "nf", "nn") for v in ("W", "M")]):
            print(row, flush=True)
