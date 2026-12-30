"""light_new/shoulder alone. cwd = tree root, PYTHONPATH=tests/hastub:tests:custom_components.
solve <plan.json>: solve 5 times with the tree's tests/stress.py, print metrics, dump the plan.
replay <plan.json>...: play each plan's power schedules through THIS tree's ThermalModel."""
import sys, json
mode, args = sys.argv[1], sys.argv[2:]
sys.argv = sys.argv[:1]
import numpy as np
import stress

LABEL = "light_new/shoulder"
SPEC = next(dict(c) for c in stress.sweep_combinations() if c["label"] == LABEL)
SPEC.pop("label")
DT = stress.DT


def floor_kh(run, room):
    floor = np.array([run["config"].get_temp_bounds((i * DT) % 24)[0] for i in range(len(room) - 1)])
    return float(np.sum(np.maximum(0.0, floor - np.asarray(room)[1:])) * DT)


def replay(run, space, dhw):
    w = stress.WeatherSeries(outdoor_temps=run["outdoor"], wind_speeds=run["wind"],
                             precipitation=run["rain"], solar_radiation=run["solar"])
    t = run["model"].simulate_trajectory_with_dhw(run["initial"], np.asarray(space), np.asarray(dhw), w, dt_hours=DT)
    names = getattr(t, "_fields", None)
    get = (lambda k: getattr(t, k)) if names else (lambda k: t[("room", "slab", "upper", "lower", "dhw", "buffer", "refused").index(k)])
    room = get("room")
    out = dict(cost=float(np.sum(run["prices"] * (np.asarray(space) + np.asarray(dhw))) * DT),
               kwh=float(np.sum(np.asarray(space) + np.asarray(dhw)) * DT),
               min_room=float(np.min(room[1:])), kh=floor_kh(run, room),
               end_room=float(room[-1]), end_slab=float(get("slab")[-1]))
    out["end_dhw"] = float(get("dhw")[-1]) if names else None
    out["end_buffer"] = float(get("buffer")[-1]) if names else None
    out["_room"] = [float(v) for v in room]
    return out


if mode == "solve":
    cpu, ref, thr, runs = [], [], [], []
    for _ in range(5):
        ref.append(stress.reference_solve()[1])
        r = stress.build_case(**SPEC)
        runs.append(r); cpu.append(r["solve_cpu_ms"]); thr.append(r["solve_thread_ms"])
    r = runs[-1]; x = r["result"]
    space = np.asarray(x.power_schedule, float)
    dhw = np.asarray(x.dhw_power_schedule or np.zeros(len(space)), float)
    room = x.room_temp_trajectory
    print("spec", SPEC)
    print(json.dumps(dict(
        objective=float(x.objective_value), predicted_cost=float(x.predicted_cost),
        sched_cost=float(np.sum(r["prices"] * (space + dhw)) * DT), dhw_heating_cost=float(x.dhw_heating_cost),
        kwh=float(np.sum(space + dhw) * DT), space_kwh=float(space.sum() * DT), dhw_kwh=float(dhw.sum() * DT),
        min_room=float(min(room[1:])), kh=floor_kh(r, room), end_room=float(room[-1]),
        end_slab=float(x.slab_temp_trajectory[-1]),
        end_dhw=float(x.dhw_temp_trajectory[-1]) if x.dhw_temp_trajectory else None,
        end_buffer=float(x.buffer_temp_trajectory[-1]) if x.buffer_temp_trajectory else None,
        status=x.status, evals=r["solver_evals"], simulate_steps=r["solver_simulate_steps"],
        evals_all=[q["solver_evals"] for q in runs], obj_all=[float(q["result"].objective_value) for q in runs],
        cpu_ms=float(np.median(cpu)), cpu_all=[round(v) for v in cpu], thread_ms=float(np.median(thr)),
        ref_ms=float(np.median(ref)), cpu_ratio=float(np.median(cpu) / np.median(ref)),
        floor=sorted({r["config"].get_temp_bounds((i * DT) % 24)[0] for i in range(r["n"])}))))
    json.dump(dict(space=space.tolist(), dhw=dhw.tolist(), room=[float(v) for v in room]), open(args[0], "w"))
else:
    r = stress.build_case(**SPEC)
    for p in args:
        d = json.load(open(p))
        o = replay(r, d["space"], d["dhw"])
        rm = o.pop("_room")
        o["max_abs_room_diff_vs_published"] = float(np.max(np.abs(np.array(rm) - np.array(d["room"]))))
        print(p.split("/")[-1], json.dumps(o))
