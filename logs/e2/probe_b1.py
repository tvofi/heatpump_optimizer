import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
from heatpump_optimizer import draw_range as dr

def row(t, minutes):
    return [t, minutes, 40.0, 25.0, 55.0, 20.0, 1.5, 1.4, 1.6, 40.0, 30.0, 5.0, 0.0, 1.5, 0.1, "sweep", "space"]

def scenario(label, stamp_min):
    now_min = int(T0.timestamp() // 60)
    rows = [row(now_min - 120, 20), row(stamp_min, 20)]
    cols = {n: ",".join(str(r[i]) for r in rows) for i, n in enumerate(dr.MAP_COLUMNS)}
    start = (now_min - 180) * 60.0
    draw = {"samples": [], "map_rows": cols,
            "sweep": {"start_s": start, "last_s": start + 7200.0, "kwh": 1.0, "levels": [[1.5, 1.4, 1.6, 40.0]]}}
    c = coordinator()
    put(c._accuracy_store, {"accuracy": {"draw": draw}})
    run(c._async_load_accuracy())
    d = c._accuracy.draw
    show(f"{label} stored start_min offsets", [r[0] - now_min for r in rows])
    show(f"{label} bounded paths", c._accuracy_store.bounded)
    show(f"{label} loaded start_min - now", [r[0] - now_min for r in d.map.rows])
    show(f"{label} disk after load start_min - now", [int(x) - now_min for x in disk(c._accuracy_store)["accuracy"]["draw"]["map_rows"]["start_min"].split(",")])
    y = dr.sweep_yield(d)
    import dataclasses
    kept_run = d.map.sweep
    d.map.sweep = dataclasses.replace(kept_run, start_s=T0.timestamp() + 86400.0)
    show(f"{label} a sweep started a day after the load: steady_minutes", [l["steady_minutes"] for l in dr.sweep_yield(d)["levels"]])
    d.map.sweep = kept_run
    show(f"{label} sweep_rows_at(1.5)", dr.sweep_rows_at(d, 1.5))
    show(f"{label} sweep_yield steady_minutes", y and [l["steady_minutes"] for l in y["levels"]])
    view = dr.diagnostics_view(d, c._thermal_params, co.probe_install(c._ctx._config), T0.timestamp())
    show(f"{label} diagnostics start_min - now", [int(x) - now_min for x in view["map_rows"]["start_min"].split(",")])

now_min = int(T0.timestamp() // 60)
scenario("AHEAD", now_min + 525600)
scenario("ORDINARY", now_min - 60)
