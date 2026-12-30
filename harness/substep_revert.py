"""Judge's houses (2439c454d3 runs/exp_pop.py, seed 7) and 300 stiff houses; cwd = tree. arg: judge | stiff"""
import os, sys, dataclasses, math
sys.path[:0] = [os.path.abspath("tests/hastub"), os.path.abspath("tests"), os.path.abspath("custom_components")]
import numpy as np
from heatpump_optimizer import zone_physics as Z, zone_groups as G
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

def fields(p):
    if p.zone_groups:
        k = len(p.zone_groups)
        return [("zone_temperatures", i) for i in range(k)] + [("zone_slab_temperatures", i) for i, g in enumerate(p.zone_groups) if g.emitter_kind == "slab"] + [("buffer_tank_temperature", None)]
    n = ("upper_floor_temperature", "lower_floor_temperature", "slab_temperature") if p.two_zone_enabled else ("room_temperature", "slab_temperature")
    return [(f, None) for f in n + ("buffer_tank_temperature",)]
def get(s, f): return getattr(s, f[0]) if f[1] is None else getattr(s, f[0])[f[1]]
def bump(s, f, d):
    if f[1] is None:
        kw = {f[0]: getattr(s, f[0]) + d}
        if f[0] == "upper_floor_temperature": kw["room_temperature"] = kw[f[0]]
    else:
        t = list(getattr(s, f[0])); t[f[1]] += d; kw = {f[0]: tuple(t)}
    return dataclasses.replace(s, **kw)
def start(p, room, slab, tank, out=0.):
    kw = dict(room_temperature=room, upper_floor_temperature=room, lower_floor_temperature=room, slab_temperature=slab, buffer_tank_temperature=tank, outdoor_temperature=out)
    if p.zone_groups:
        kw["zone_temperatures"] = (room,) * len(p.zone_groups); kw["zone_slab_temperatures"] = (slab,) * len(p.zone_groups)
    return ThermalState(**kw)
def vec(s, F): return np.array([get(s, f) for f in F])
def jac(m, F, s0, h):
    J = np.zeros((len(F), len(F)))
    for j, f in enumerate(F):
        a = m.simulate_step(bump(s0, f, 1e-3), 0., 0., dt_hours=h); b = m.simulate_step(bump(s0, f, -1e-3), 0., 0., dt_hours=h)
        J[:, j] = (vec(a, F) - vec(b, F)) / 2e-3
    return J
def count(p): return Z.nzone_substeps(p, G.zone_arrays(p.zones), .25, False)

def judge():
    r = np.random.default_rng(7)
    for kind in ("plausible", "extreme"):
        res = []
        for i in range(400):
            two = bool(r.random() < .6); e = kind == "extreme"
            p = ThermalParameters(two_zone_enabled=two, mixing_valve_mode="manual", mixing_valve_target=21., internal_gains=0., buffer_tank_volume=float(r.choice([35, 50, 100, 200, 300, 500, 750, 1000])),
                max_electrical_power=float(r.uniform(2, 8)), emitter_design_delta_t=float(r.uniform(.5, 5) if e else r.uniform(5, 15)), radiator_power_fraction=float(r.uniform(.1, .9)), emitter_evidence=float(r.choice([0., .5, 1.])),
                upper_floor_thermal_mass=float(r.uniform(.25, 2) if e else r.uniform(2, 10)), lower_floor_thermal_mass=float(r.uniform(.5, 10)), slab_thermal_mass=float(r.uniform(.3, 10)), room_thermal_mass=float(r.uniform(.5, 2) if e else r.uniform(3, 15)),
                upper_floor_heat_loss=float(r.uniform(.05, .5)), lower_floor_heat_loss=float(r.uniform(.05, .5)), inter_zone_transfer=float(r.uniform(.05, 1.)))
            n = count(p); m = ThermalModel(p); F = fields(p); s0 = start(p, 21., 25., 60.)
            J = jac(m, F, s0, .25 / n); res.append((i, n, J.min(), max(abs(np.linalg.eigvals(J))), jac(m, F, s0, .25).min(), p))
        bad = [x for x in res if x[2] < -1e-6]
        ns = [x[1] for x in res]
        print(f"{kind}: n sum {sum(ns)} max {max(ns)}; sub-step matrix negative {len(bad)}; whole 0.25 h step matrix negative {sum(x[4] < -1e-6 for x in res)}")
        for i, n, mn, rho, full, p in bad:
            err, order, env = traj(p, 96)
            print(f"  house {i} two={p.two_zone_enabled} n={n} min {mn:+.4f} radius {rho:.4f} full-step min {full:+.4f}; vs 1-min {err:.4f} K; order reversal {order:.2e} K; above hottest store {env:.2e} K")

def traj(p, N=48):
    """(worst |0.25 h - 1 min| K, worst order reversal K, worst room above the hottest start store K)"""
    m = ThermalModel(p); F = fields(p); err = order = env = 0.
    air = [i for i, f in enumerate(F) if f[0] in ("zone_temperatures", "upper_floor_temperature", "lower_floor_temperature", "room_temperature")]
    for tank, power in ((60., np.zeros(N)), (30., np.where((np.arange(N) // 4) % 2 == 0, p.max_electrical_power, 0.))):
        s0 = start(p, 19., 22., tank)
        def run(s, pw):
            out = []
            for x in pw:
                s = m.simulate_step(s, float(x), 0., dt_hours=.25); out.append(vec(s, F))
            return np.array(out)
        a = run(s0, power); s = s0; fine = []
        for x in power:
            for _ in range(15): s = m.simulate_step(s, float(x), 0., dt_hours=1 / 60)
            fine.append(vec(s, F))
        err = max(err, np.abs(a - np.array(fine)).max())
        for f in F: order = max(order, -(run(bump(s0, f, 1.), power) - a).min())
        order = max(order, -(run(s0, np.minimum(power + .2, p.max_electrical_power)) - a).min())
        if not power.any(): env = max(env, a[:, air].max() - tank)
    return err, order, env

def three():
    r = np.random.default_rng(7)
    for kind in ("plausible", "extreme"):
        for i in range(400):
            two = bool(r.random() < .6); e = kind == "extreme"
            p = ThermalParameters(two_zone_enabled=two, mixing_valve_mode="manual", mixing_valve_target=21., internal_gains=0., buffer_tank_volume=float(r.choice([35, 50, 100, 200, 300, 500, 750, 1000])),
                max_electrical_power=float(r.uniform(2, 8)), emitter_design_delta_t=float(r.uniform(.5, 5) if e else r.uniform(5, 15)), radiator_power_fraction=float(r.uniform(.1, .9)), emitter_evidence=float(r.choice([0., .5, 1.])),
                upper_floor_thermal_mass=float(r.uniform(.25, 2) if e else r.uniform(2, 10)), lower_floor_thermal_mass=float(r.uniform(.5, 10)), slab_thermal_mass=float(r.uniform(.3, 10)), room_thermal_mass=float(r.uniform(.5, 2) if e else r.uniform(3, 15)),
                upper_floor_heat_loss=float(r.uniform(.05, .5)), lower_floor_heat_loss=float(r.uniform(.05, .5)), inter_zone_transfer=float(r.uniform(.05, 1.)))
            if e and i in (23, 99, 252):
                err, order, env = traj(p, 96)
                print(f"house {i}: n={count(p)} vs 1-min {err:.4f} K; order reversal {order:.2e}; above water {max(env,0):.2e}")

def stiff():
    r = np.random.default_rng(11); U = lambda a, b: float(r.uniform(a, b)); tot = {}
    for i in range(300):
        kind = ("one", "two", "groups")[i % 3]; c = U(.2, 3.)
        kw = dict(mixing_valve_mode="manual", mixing_valve_target=21., internal_gains=0., buffer_tank_volume=float(r.choice([35, 50, 100, 200, 300, 500, 750])),
            max_electrical_power=U(2, 8), emitter_design_delta_t=U(.5, 10), radiator_power_fraction=U(.1, .9), emitter_evidence=float(r.choice([0., .5, 1.])))
        if kind == "groups":
            k = int(r.integers(2, 5))
            kw["zone_groups"] = tuple(G.ZoneGroupSpec(f"r{j}", f"r{j}", thermal_mass_kwh_per_k=U(.3, 2), ua_share=U(.5, 2), emitter_share=U(.5, 2),
                emitter_kind="slab" if j % 2 else "direct", slab_mass_kwh_per_k=U(.3, 2) if j % 2 else 0., slab_transfer_kw_per_k=U(.2, 3) if j % 2 else 0.,
                adjacency=((f"r{j-1}", U(.2, 3)),) if j else ()) for j in range(k))
        else:
            kw.update(two_zone_enabled=kind == "two", room_thermal_mass=U(.3, 2), upper_floor_thermal_mass=U(.3, 2), lower_floor_thermal_mass=U(.3, 2), slab_thermal_mass=U(.3, 2),
                slab_heat_transfer=U(.2, 3), inter_zone_transfer=c, upper_floor_heat_loss=U(.05, .5), lower_floor_heat_loss=U(.05, .5))
        p = ThermalParameters(**kw); n = count(p); F = fields(p); m = ThermalModel(p); s0 = start(p, 19., 22., 45.)
        h = .25 / n; J = jac(m, F, s0, h).min(); Jf = jac(m, F, s0, .25).min()
        err, order, env = traj(p)
        tot.setdefault(kind, []).append((n, J, Jf, err, order, env))
    tot["all"] = [x for v in list(tot.values()) for x in v]
    np.save("<result>/out/substep_stiff_%s.npy" % os.path.basename(os.getcwd()), np.array(tot["all"]))
    for k, v in tot.items():
        a = np.array(v)
        print(f"{k:6} houses {len(a)}: n max {a[:,0].max():.0f} mean {a[:,0].mean():.3f} | sub-step matrix neg {int((a[:,1]<-1e-6).sum())} (worst {a[:,1].min():+.4f}) | 0.25h-step matrix neg {int((a[:,2]<-1e-6).sum())} | "
              f"order reversed {int((a[:,4]>1e-6).sum())} (worst {a[:,4].max():.2e} K) | room above water {int((a[:,5]>1e-6).sum())} (worst {max(a[:,5].max(),0):.2e} K) | worst vs 1-min {a[:,3].max():.4f} K, mean {a[:,3].mean():.4f}")
{"three": three, "judge": judge, "stiff": stiff}[sys.argv[1]]()
