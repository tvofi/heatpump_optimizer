import sys, types, datetime as dt
from heatpump_optimizer import room_source as rs
cfg = {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.s"}
params = types.SimpleNamespace(two_zone_enabled=False, upper_floor_area_ratio=0.5)
now = dt.datetime(2026, 12, 19, tzinfo=dt.timezone.utc)
mx, mz, var, slope = 10.0, 5.0, 25.0, -2.0
st = rs.SlotState(release_kw=2.0, mean_kw=2.0, delivered_kwh=0.5, last_at=now, excess_k=10.0, mean_excess_k=10.0,
                  coeff_kw_per_k=0.08, coeff_samples=100, coeff_moments=(100.0, mx, mz, mx*mx + var, mx*mz + slope*var))
states = {"a": st}
slot = rs.fold_coefficient(states, cfg, params, -0.2, 3.0, 0.25)
print("folded", slot, "coeff_kw_per_k", states["a"].coeff_kw_per_k)
spec = rs.learned_spec(rs.specs(cfg)[0], states["a"])
print("learned surface_coeff", spec.surface_coeff)
