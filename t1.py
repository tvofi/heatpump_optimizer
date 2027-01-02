"""Time of single plans: the house of upd2 a/0 from a stored state, at several loss scales. t1.py <json> <index> <scale>..."""
import os, sys, json, time, datetime
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import upd2 as U, numpy as np, golden as G
from dataclasses import replace
from profiles import solve_inputs
store = json.load(open(sys.argv[1])); case = U.SETS["a"][int(sys.argv[2])]; was = store.get(repr(case))
kind, kw, loss, truth, valve, top, mean = case
for s in map(float, sys.argv[3:]):
    b = U.house(kind, kw, loss, valve in ("W",), top); opt = b["optimizer"]; p = opt.model.params; st = b["state"]
    p.house_heat_loss_scale = s
    if was: st = replace(st, **{k: v for k, v in was["state"].items() if v is not None})
    n = len(b["prices"]); prices = np.asarray(b["prices"], float); out = mean + 4.0 * np.sin(2 * np.pi * (np.arange(n) / n - 0.3)); z = np.zeros(n)
    t = time.process_time(); r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=prices, outdoor_temps=out, wind_speeds=z, precipitation=z, solar_radiation=z, start_time=G.START))
    print(f"{valve} {kw} {loss} x{s}: {time.process_time()-t:.1f} s cpu, {sum(map(float, r.power_schedule))/4:.0f} kWh, tank {max(map(float, r.buffer_temp_trajectory)):.1f}", flush=True)
