from heatpump_optimizer import topology as t
from heatpump_optimizer import room_source as rs
base = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "room_source_a_kind": "masonry", "room_source_b_kind": "air-to-air"}
keys = {k for k, _s, _r in rs.ENTITY_ROLES}
en = {s["key"]: s["label"] for s in t.describe_setup(base)["slots"] if s["key"] in keys}
for lang in t._TRANSLATIONS:
    lab = {s["key"]: s["label"] for s in t.describe_setup(base, lang)["slots"] if s["key"] in keys}
    same = sorted(k for k in lab if lab[k] == en[k])
    print(f"LANG {lang}: {len(lab)} room-source slots, {len(same)} untranslated {same}")
