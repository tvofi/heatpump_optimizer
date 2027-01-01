"""Plans and their replay on plants whose real emitters differ from what the plan believes: python3 lifts.py <set>

Sets: size (pump and loss, floor and radiators), cold (a design day of 26, 36 or 51 K, the house where it lives), learned (loss learned at s times).
Runs in the tree it stands in, PYTHONPATH=tests/hastub:tests. Emitter truth is a strength on the first figure, or the nameplate's straight line."""
import os, sys, time
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests/hastub"), os.path.join(os.getcwd(), "tests")]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import golden as G
from profiles import solve_inputs
from custom_components.heatpump_optimizer import emitters as E
R, F = E.EMITTER_RADIATORS, E.EMITTER_FLOOR

def plant(kind, loss, kw, scale, strength=None, rated=False):
    po = {**G.SCENARIOS["valve_storage"].get("param_overrides", {}), "upper_floor_emitter": None, "lower_floor_emitter": kind, "heat_loss_coefficient": loss,
          "max_electrical_power": kw, "house_heat_loss_scale": scale}
    if strength is not None:
        po["emitter_output"] = (("house", strength),)
        if "emitter_evidence" in E.ThermalParameters.__dataclass_fields__ if hasattr(E, "ThermalParameters") else False:
            po["emitter_evidence"] = 1.0
    if rated:
        po["emitters_rated"] = True
    return G.make(**{**G.SCENARIOS["valve_storage"], "two_zone": False, "param_overrides": po})

def job(a):
    label, kind, loss, kw, scale, shift, believe, truth = a
    t0 = time.time(); b = plant(kind, loss, kw, scale, believe); n = len(b["prices"]); out = np.asarray(b["outdoor"], float) + shift
    r = b["optimizer"].optimize(inputs=solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=out, wind_speeds=b["wind"], precipitation=b["rain"],
                                                    solar_radiation=b["solar"], start_time=G.START))
    pw = [float(x) for x in r.power_schedule]; row = f"{label:44} {out.min():4.0f}..{out.max():3.0f} C kwh {sum(pw)/4:6.1f} cost {float(r.predicted_cost):6.1f} promised {min(r.room_temp_trajectory):5.2f}"
    for name, kw_ in truth:
        q = plant(kind, loss, kw, scale, **kw_); st = q["state"]; room = []
        for k in range(n):
            st = q["optimizer"].model.simulate_step(st, pw[k], float(out[k]), wind_speed=float(b["wind"][k]), precipitation=float(b["rain"][k]),
                                                    solar_radiation=float(b["solar"][k]), dt_hours=0.25, hour_of_day=(k / 4) % 24)
            room.append(float(st.room_temperature))
        row += f" | {name} {min(room):5.2f}"
    return row + f" ({time.time()-t0:.0f}s)"

base = "emitters_rated" not in G.ThermalParameters.__dataclass_fields__
name_t = ("nameplate true", {} if base else {"rated": True})
S = lambda s: (f"strength {s:.2f} true", {"strength": s})
def jobs(what):
    if what == "size":
        for kind, loss, kw in ((F, .15, 3.), (F, .2, 3.), (F, .25, 3.), (F, .15, 5.), (F, .25, 5.), (F, .3, 5.), (R, .15, 3.), (R, .25, 5.), (R, .15, 5.)):
            yield (f"{kind} {kw:.0f} kW loss {loss}", kind, loss, kw, 1.0, 0.0, None, [name_t] + ([] if base else [S(1.0)]))
    if what == "cold":
        for lift, shift in ((26., 5.), (51., -4.), (51., -14.)):
            for believe in ((None,) if base else (None, lift / 36)):
                yield (f"radiators, built for a {lift:.0f} K day, believes {believe or 'start'}", R, .15, 5., 1.0, shift, believe, [] if base else [S(lift / 36)])
    if what == "learned":
        for s, shift in ((.6, -8.), (1.5, 0.)):
            for believe in ((None,) if base else (None, s)):
                yield (f"radiators, loss learned {s}, believes {believe or 'start'}", R, .15, 5., s, shift, believe, [] if base else [S(1.0), S(s)])

if __name__ == "__main__":
    todo = [j for w in sys.argv[1:] for j in jobs(w)]
    with ProcessPoolExecutor(3) as ex:
        for row in ex.map(job, todo):
            print(row, flush=True)
