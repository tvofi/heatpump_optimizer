import inspect, datetime as dt
from heatpump_optimizer import store, room_source as rs
now = dt.datetime(2026, 12, 19, 12, tzinfo=dt.timezone.utc)
at = (now - dt.timedelta(hours=5)).isoformat()
old = {"a": {"stored_kwh": 20.0, "core_lead_kwh": 0.0, "firing_since": None, "ignition_surface_c": None, "at": at}}
new = {"a": {**old["a"], "surface_coeff": 0.08, "coeff_samples": 642, "decay_hours": 10.0, "tau_samples": 595}}
bad = {"a": {**old["a"], "surface_coeff": 9.0, "decay_hours": 100.0}}
print("admitted sig:", inspect.signature(store.admitted))
for name, rec in (("old", old), ("new", new), ("bad", bad)):
    try: print(name, "admitted:", store.admitted({"room_source": rec}), "off_domain:", store.off_domain({"room_source": rec}))
    except Exception as e: print(name, "admitted call error", type(e).__name__, e)
for label, cfg in (("surface-only, empty options", {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.s"}),
                   ("surface-only, entered coeff", {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.s", "room_source_a_surface_coeff": 0.04}),
                   ("surface+flag, empty", {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.s", "room_source_a_flag_entity": "binary_sensor.f"}),
                   ("surface+flag, entered decay", {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.s", "room_source_a_flag_entity": "binary_sensor.f", "room_source_a_decay_hours": 6.0})):
    sp = rs.specs(cfg)
    print(label, [(s.coeff_learned, s.tau_learned) for s in sp])
    for nm, rec in (("old", old), ("new", new), ("bad", bad)):
        st = {}
        rs.restore(st, cfg, rec, now)
        a = st.get("a")
        print("  restore", nm, "->", None if a is None else (round(a.stored_kwh, 4), a.coeff_kw_per_k, a.tau_h, a.coeff_samples, a.tau_samples), "dump keys:", sorted(rs.dump(st, cfg, now).get("a", {})))
