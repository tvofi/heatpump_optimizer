"""Three facts about stored records: a record learned from the nameplate start read from the first figure; a value with
no samples; which slab a loop reading reaches. python3 records.py (root of the tree, PYTHONPATH=tests/hastub)"""
import os, sys
sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
from dataclasses import replace
from first_figures import houses
from custom_components.heatpump_optimizer import emitter_learning as L, emitters as E, thermal_learning as T, zone_groups as Z
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalState
real = L.zone_specs
first = lambda q: tuple(s._replace(start=1.0) for s in real(q))
H = dict(houses())
p = H["one zone, radiators"]; spec = real(p)[0]
print("record learned from the nameplate start, read by the old and the new rule (true strength 1)")
for n_h in (0, 2, 6, 24, 72):
    L.zone_specs = real; lr = L.EmitterLearner(); lr.ensure_specs(p)
    load = E.configured_loss(p) * 26.0; lo, hi = 21.0, 90.0
    for _ in range(60):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if L._zone_unit_draw(spec, mid, 21.0, None, 1.0)[0] < load else (lo, mid)
    for q in range(4 * n_h + 2):
        lr.observe(p, L.make_sample(p, q / 4, tank_c=hi, outlet_c=hi, rooms_c=(21.0,), outdoor_c=-5.0, pump_heat_kw=load + float(L.buffer_loss_kw(p, hi)),
                                    pump_on=True, has_heat_meter=True, has_outlet=True, room_frozen=True))
    raw = lr.as_dict(); out = []
    for rule in (real, first):
        L.zone_specs = rule; x = L.EmitterLearner(); x.load(raw, p, metered=True); out.append((x.in_use(p), x.count, float(x.scales[0])))
    print(f"  {n_h:3} h: samples {out[0][1]:3}  old {out[0][2]:.3f}  new {out[1][2]:.3f}  evidence old {out[0][0][1]:.2f}")
L.zone_specs = real
print("a stored value with no samples"); got = []
T._stored_learner({"house_heat_loss_scale": 1.4, "house_heat_loss_samples": 0}, "house_heat_loss_scale", "house_heat_loss_samples", got.append)
print("  house loss scale applied:", got)
print("zone groups: nameplate against first figure, kW/K")
for name in ("two zones, radiators over radiators", "two zones, radiators over floor"):
    q = H[name]
    try:
        q = replace(q, zone_groups=Z.legacy_zone_groups(q))
        print(f"  {name}: active={q.nzone_active}", [(g.emitter_kind, round(a, 3), round(E.nzone_first_ua(q, g), 3)) for g, a in zip(q.zone_groups, E.nzone_nameplate_uas(q))])
    except Exception as err: print("  ", type(err).__name__, err)
print("slabs a loop reading of 38 C reaches")
for name, q in H.items():
    st = ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, slab_temperature=22.0)
    st = E.with_upper_slab(E.floor_slabs(q), st); ThermalModel(q).update_slab_from_return_temp(st, 38.0)
    print(f"  {name:38} {E.read_fields(q)} lower-or-only={st.slab_temperature:.1f} upper={st.upper_slab_temperature}")
