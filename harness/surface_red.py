"""Terms of the failing features_surface.py stiff-house sub-step check. cwd = tree."""
import sys, math
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import numpy as np
from heatpump_optimizer import zone_groups as zg, zone_physics as zp, valve_store as vs, emitters as em
from heatpump_optimizer.thermal_model import ThermalParameters as P

stiff = tuple(zg.ZoneGroupSpec(
    f"r{k}", f"r{k}", thermal_mass_kwh_per_k=0.01, emitter_kind="slab" if k % 2 else "direct",
    slab_mass_kwh_per_k=0.02 if k % 2 else 0.0, slab_transfer_kw_per_k=0.5 if k % 2 else 0.0,
    adjacency=tuple((f"r{j}", 5.0) for j in range(k))) for k in range(32))
z = zg.zone_arrays(stiff)
a = zp.nzone_substeps(P(zone_groups=stiff), z, 0.25, False)
p = P(zone_groups=stiff, mixing_valve_mode="manual", buffer_tank_volume=5000.0)
b = zp.nzone_substeps(p, z, 0.25, False)
want = math.ceil(vs.valve_ua(P()) / 32 / 0.01 * 0.25)
print(f"term1 (no valve == 1): got {a} want 1 -> {a == 1}")
print(f"term2 (valve): got {b} want {want} -> {b == want}")
ua, c_buf = vs.valve_ua(p), vs.buffer_capacity(p)
drawn = np.array(em.zone_conductances(p))
beside = np.array(p.zone_heat_losses) + z.conductance.sum(axis=1)
own = np.where(z.is_slab, z.k_slab, beside)
m = z.c_node
i = int(np.argmax(drawn / m)); j = int(np.argmax(np.where(drawn > 0, (drawn + own) / m, 0)))
print(f"valve_ua {ua:.6g} (of NzP() {vs.valve_ua(P()):.6g}) tanks ua/c_buf {ua / c_buf:.6g} /h; ratio {zp.EULER_MONOTONE_MAX_RATIO}")
print(f"max drawn/c_node {drawn[i] / m[i]:.6g} /h at r{i}; max (drawn+own)/c_node {(drawn[j] + own[j]) / m[j]:.6g} /h at r{j}: "
      f"drawn {drawn[j]:.6g} own {own[j]:.6g} mass {m[j]:.6g} slab={bool(z.is_slab[j])}; worst rate used {zp._worst_substep_rate(p, z, False):.6g}")
