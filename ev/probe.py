import sys, json, copy, concurrent.futures as cf
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import setup_outcomes as so
from heatpump_optimizer import thermal_model as TM
houses = {h["id"]: h for h in so.load_curated_fixtures()["houses"]}
base = houses["stv_store_combi_hybrid"]
def variant(name):
    e = copy.deepcopy(base); c = e["config"]
    if name == "uniform": c.update(combi_store="uniform", combi_charge_below=0.7)
    if name == "unasked": c["combi_store"] = "unasked"
    if name == "migrated":
        c.pop("combi_store"); c["dhw_combi_tank_enabled"] = True; e["config"] = TM.store_as_two_tanks(c)
    if name == "separate": c.pop("combi_store")
    if name == "no_hybrid": c.pop("hybrid_source_enabled", None)
    return name, e
def run(nv):
    n, e = nv
    out = so.run_curated_house(e, do_twin=False)
    pc = out.get("plant_check") or {}
    return n, {k: pc.get(k) for k in ("missed_hw_h", "dhw_floor_min_c", "dhw_floor_target_c", "dhw_floor_violated", "source_kw_sum")}
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(4) as ex:
        for n, r in ex.map(run, [variant(v) for v in ("layered", "uniform", "unasked", "migrated", "separate", "no_hybrid")]):
            print(n, json.dumps(r), flush=True)
