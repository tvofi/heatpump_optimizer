"""Random plausible and extreme valved houses: is one sub-step of the count's length monotone, and what does the count become?"""
import sys, os, io, contextlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from exp_mono import matrix, Z, G
from heatpump_optimizer.thermal_model import ThermalParameters
r = np.random.default_rng(7); out = {"plausible": [], "extreme": []}
for kind in out:
    for i in range(400):
        two = bool(r.random() < .6); e = kind == "extreme"
        p = ThermalParameters(two_zone_enabled=two, mixing_valve_mode="manual", mixing_valve_target=21., internal_gains=0., buffer_tank_volume=float(r.choice([35, 50, 100, 200, 300, 500, 750, 1000])),
            max_electrical_power=float(r.uniform(2, 8)), emitter_design_delta_t=float(r.uniform(.5, 5) if e else r.uniform(5, 15)), radiator_power_fraction=float(r.uniform(.1, .9)), emitter_evidence=float(r.choice([0., .5, 1.])),
            upper_floor_thermal_mass=float(r.uniform(.25, 2) if e else r.uniform(2, 10)), lower_floor_thermal_mass=float(r.uniform(.5, 10)), slab_thermal_mass=float(r.uniform(.3, 10)), room_thermal_mass=float(r.uniform(.5, 2) if e else r.uniform(3, 15)),
            upper_floor_heat_loss=float(r.uniform(.05, .5)), lower_floor_heat_loss=float(r.uniform(.05, .5)), inter_zone_transfer=float(r.uniform(.05, 1.)))
        n = Z.nzone_substeps(p, G.zone_arrays(p.zones), .25, False); J = matrix(p, .25/n)[1]; out[kind].append((n, J.min()))
for k, v in out.items():
    a = np.array(v); print(f"{k}: {len(a)} houses, counts sum {a[:,0].sum():.0f} max {a[:,0].max():.0f}, non-monotone (< -1e-6) {np.sum(a[:,1]<-1e-6)}, worst entry {a[:,1].min():+.4f}")
    np.save((f"<result>/out/pop-{k}-{os.path.basename(os.getcwd())}.npy"), a)
