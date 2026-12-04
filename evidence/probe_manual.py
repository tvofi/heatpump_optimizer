import copy
from custom_components.heatpump_optimizer.manual_plan import ManualOverride, ManualPlanError

BASE = {
    "space_slots": [{"start": "2029-12-31T01:00:00+00:00", "end": "2029-12-31T02:00:00+00:00"}],
    "dhw_slots": [{"start": "2029-12-31T03:00:00+00:00", "end": "2029-12-31T04:00:00+00:00"}],
    "expires_at": "2030-01-01T00:00:00+00:00",
    "created_at": "2029-12-31T00:00:00+00:00",
}

def mut(**kw):
    d = copy.deepcopy(BASE)
    for k, v in kw.items():
        if k == "dhw_start":
            d["dhw_slots"][0]["start"] = v
        elif k == "dhw_end":
            d["dhw_slots"][0]["end"] = v
        elif k == "space_start":
            d["space_slots"][0]["start"] = v
        else:
            d[k] = v
    return d

CASES = [
    ("a valid", BASE),
    ("b dhw start=x", mut(dhw_start="x")),
    ("c dhw end=x", mut(dhw_end="x")),
    ("d space_slots={'a':1}", mut(space_slots={"a": 1})),
    ("e space_slots='x'", mut(space_slots="x")),
    ("f space_slots=7", mut(space_slots=7)),
    ("g expires_at=x", mut(expires_at="x")),
    ("h created_at=x", mut(created_at="x")),
    ("i dhw_slots={'a':1}", mut(dhw_slots={"a": 1})),
    ("j space start=x", mut(space_start="x")),
]

for name, data in CASES:
    try:
        o = ManualOverride.from_dict(data)
        s = len(o.space_slots) if o.space_slots is not None else None
        d = len(o.dhw_slots) if o.dhw_slots is not None else None
        print(f"{name} -> kept (space={s}, dhw={d})")
    except Exception as e:
        print(f"{name} -> raised {type(e).__name__}: {e}")
