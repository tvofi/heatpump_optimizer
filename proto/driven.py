"""Two counts behind the note. python3 proto/driven.py ROWS, from the repository root (ROWS: d12_no_worse/rows.json at 80b11054).
1. How many planned steps today's curve rail forces the pump on in, on solves of rows with no heat curve to write to.
2. Which rows of the harness have a mask to play, by the gate of section 4."""
import sys, json, collections
rows = sys.argv[1]; sys.argv = ["loop.py"]
exec(open(__file__.replace("driven.py", "loop.py")).read().split("if __name__")[0])
from heatpump_optimizer import heat_curve
R = [(k, n, w) for k, n, w in json.load(open(rows)) if isinstance(w, dict)]
why = collections.Counter(why_not(w["config"]) or "mask to play" for _, _, w in R)
print("rows by the gate:", dict(why), "| rows given as a bare tuple, no house to read:", 1116 - len(R))
print("of the rows with a mask, layout as the product reads it:", dict(collections.Counter(TM.ThermalParameters.from_config(w["config"]).topology_layout for _, _, w in R if not why_not(w["config"]))))
forced = steps = houses = 0
for k, n, w in [r for r in R if not heat_curve.commanded(r[2]["config"])][::110]:
    p = TM.ThermalParameters.from_config(w["config"]); cfg = O.OptimizationConfig.from_mapping(w["config"])
    f = [np.asarray(x, float)[:96] for x in weather(w["climate"], START)]
    st = TM.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(f[0][0]), dhw_temperature=50.0, dhw_hours_since_legionella=20.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=45.0, wood_tank_temperature=45.0 if p.wood_tank_configured else None)
    r = O.HeatPumpOptimizer(TM.ThermalModel(p), cfg).optimize(inputs=solve_inputs(initial_state=st, prices=np.asarray(prices(w["price"], START), float)[:96], outdoor_temps=f[0], wind_speeds=f[1], precipitation=f[2], solar_radiation=f[3], start_time=START))
    d = np.abs(np.array(r.displace_schedule)) > 0.01; houses += 1; steps += len(d); forced += int(d.sum())
print(f"no curve to write to: {houses} houses solved, the computed value forces the pump on in {forced} of {steps} steps")
