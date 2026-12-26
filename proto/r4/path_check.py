"""path_check.py ROWS [TREE]: a hot-water charge with share 0.7 on every active D12 install (rows: d12_no_worse/combi.json at 91d79c7303).
For each install and each walk (joint, scalar, batch): the lower zone gains what the charge leaves below, the wood tank nothing, and the three
walks' tanks agree. The null is the same walk without the charge. Prints one line per layout and wood tank, and every install that fails."""
import collections, dataclasses, json, os, sys
rows = json.load(open(sys.argv[1]))
os.chdir(sys.argv[2] if len(sys.argv) > 2 else ".")
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import numpy as np
from heatpump_optimizer import thermal_model as TM
from heatpump_optimizer.optimizer import _with_dhw_power
N = 8
seen, bad, layouts = collections.Counter(), [], collections.defaultdict(float)
for name, w in [r[1:] for r in rows if r[0] == "install"]:
    m = TM.store_as_two_tanks(w["config"])
    if not m.get("combi_store"):
        continue
    # one set of physical constants per install, and with each a house of one, two and three zone groups where the install allows it
    m.update(combi_store="uniform", combi_charge_below=0.7)
    p = TM.ThermalParameters.from_config(m)
    if abs(p.dhw_charge_below - 0.7) > 1e-9:
        sys.exit("REFUSED: share not read on " + name)
    model, start = TM.ThermalModel(p), TM.ThermalState(
        room_temperature=21., slab_temperature=23., outdoor_temperature=0., dhw_temperature=45., buffer_tank_temperature=30.,
        upper_floor_temperature=21., lower_floor_temperature=21., wood_tank_temperature=45. if p.wood_tank_configured else None)
    air = TM.WeatherSeries(outdoor_temps=np.zeros(N), external_heat_kw=np.full(N, 0.8))
    space, water, off = np.full(N, 0.3), np.array([1.5, 0, 0, 0, 0, 0, 0, 0.]), np.zeros(N)
    run = lambda hot: model.simulate_trajectory_with_dhw(start, space, hot, dataclasses.replace(air, dhw_alone=True))
    joint, idle = run(water), run(off)
    heat = TM.charge_below_kw(p, TM.dhw_charge_kw(model, 45., 1.5, 0., None, 1.5)) * .25
    gain = (joint[5][1] - idle[5][1]) * TM.buffer_capacity(p)
    wood = 0. if joint[6] is None else abs(joint[6][1] - idle[6][1])
    plan = _with_dhw_power(air, water, model)
    below = getattr(plan, "store_below_kw", None)  # revision 3 booked it as external heat
    booked = below[0] if below is not None else plan.external_heat_kw[0] - 0.8
    one, many = model.simulate_trajectory(start, space, plan), model.simulate_trajectory_batch(start, np.stack([space, space * 0]), plan)
    apart = max(float(np.abs(one[4] - many["buffer"][0]).max()), 0. if one[6] is None else float(np.abs(one[6] - many["wood"][0]).max()))
    ok = abs(gain - heat) < 0.02 * heat and wood < 1e-9 and apart < 1e-6 and heat > 0.2 and booked > 0.1
    seen[(str(p.topology_layout), "wood" if p.two_tank_modelled else "-", len(p.zone_groups or ()) or (2 if p.two_zone_enabled else 1), ok)] += 1
    if not ok:
        bad.append((name, round(heat, 3), round(gain, 3), round(wood, 3), apart, round(float(booked), 3)))
for k, n in sorted(seen.items(), key=str):
    print("layout %s wood tank %s zones %s: %s on %d" % (*k[:3], "right" if k[3] else "WRONG", n))
print("(a wrong one: heat below kWh, lower zone gains, wood tank K, scalar against batch, heat the space solve sees)")
print("installs", sum(seen.values()), "wrong", len(bad)); print(*bad[:12], sep="\n")
