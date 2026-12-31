"""Plan one curated combi house at the tree in the current directory and store what its plant check was given."""
import json, os, pickle, sys
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import numpy as np
import setup_outcomes as so
from heatpump_optimizer import thermal_model as TM
hid, out = sys.argv[1:3]
house = next(h for h in so.load_curated_fixtures()["houses"] if h["id"] == hid)
for k in ("combi_store", "dhw_combi_tank_enabled"): house["config"].pop(k, None)
if len(sys.argv) > 3:
    # the setup a v11.3.5 user had there (its fixture file), as the entry migration translates it
    old = next(h for h in json.load(open(sys.argv[3]))["houses"] if h["id"] == hid)
    house["config"] = TM.store_as_two_tanks(old["config"])
got = {}
real = so.check_plant_and_dhw_floor
def spy(cfg, p, climate, result, **k):
    opt = k.get("opt")
    a = lambda n: None if getattr(result, n, None) is None else np.array(getattr(result, n), dtype=float)
    got.update(cfg=dict(cfg), climate=climate, pw=a("power_schedule"), dq=a("dhw_power_schedule"), sq=a("source_kw_schedule"),
               ts=list(result.timestamps), dhw=a("dhw_temp_trajectory"), buf=a("buffer_temp_trajectory"), slab=a("slab_temp_trajectory"),
               room=a("room_temp_trajectory"), req=np.array(getattr(opt, "_dhw_requirement", []) if opt else []),
               state={n: v for n, v in vars(k["initial_state"]).items() if isinstance(v, (int, float, type(None)))} if k.get("initial_state") else None)
    got["check"] = real(cfg, p, climate, result, **k)
    return got["check"]
so.check_plant_and_dhw_floor = spy
r = so.run_curated_house(house, do_twin=False)
got["errs"] = so._realistic_failure_reasons(r)
pickle.dump(got, open(out, "wb"))
print(hid, got["errs"], json.dumps(got["check"]))
