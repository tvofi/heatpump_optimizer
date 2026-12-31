"""D9.M1 sse_per_gradient: simulate-step-equivalents per gradient evaluation of every descent of every solve.

Metric: scalar ``ThermalModel.simulate_step`` calls / horizon steps + rows of
``ThermalModel.simulate_trajectory_batch``, inside one computed
``optimizer._fused_value_and_gradient`` evaluation (memo hits compute nothing
and are not evaluations). One row = one simulated horizon, the unit of the
owner's "96 ... not ~9,300"; free variables + 1 is the floor.
Also: descents that fall off the batch (``jac`` None), SSE outside gradients,
the DHW planner's own tank steps and CPU share, and which of the 34 enumerated
sites each case executes. Key: work done inside the evaluation, not its shape.
Hooks: heatpump_optimizer.optimizer:_fused_value_and_gradient, _lbfgsb_run,
_multi_start_minimize; thermal_model:ThermalModel; dhw_planner:DhwPlanner.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/sse_per_gradient.py [--jobs 3] [--only a,b] [--perturb nobatch|unfused]
Perturbation: nobatch (``_bounds_supported_by_batch`` -> False) takes every
descent off the batch: descents_unbatched 0 -> all, solve CPU x 16 to x 30; the horizon (horizon_6h 25, horizon_48h 193).
Expected: max_rows_per_gradient_96 = 97, gradients_over_free_plus_one = 0; tolerance exact.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core cloud x86-64 container.
"""
import _rig
import asyncio
import json
import os
import subprocess
import sys
import threading
import time
import types
from concurrent.futures import ThreadPoolExecutor

ZONES = {"g1": 1, "g2": 2, "g3": 3, "g5": 5}
EXTRA = (
    [f"zones_{k}_{h}" for k in ZONES for h in ("space", "dhw")]
    + ["pins_off_space", "pins_off_both", "pins_exhausted", "stops_1z", "stops_2z", "stops_1z_nodhw", "stops_coil", "clamp_1z", "clamp_coil", "clamp_stops_2z",
       "buffer_caps", "buffer_caps_clamp", "reference_cost", "worker_fallback"])


def names():
    import golden
    import stress
    return [f"golden:{k}" for k in golden.SCENARIOS] + [f"stress:{c['label']}" for c in stress.sweep_combinations()] + [f"extra:{k}" for k in EXTRA]


def run_extra(name):
    """The shapes no golden or stress scenario carries; each names the enumerated branch it is for."""
    import numpy as np
    import golden
    from profiles import solve_inputs
    from heatpump_optimizer import coordinator as cm, whatif, zone_groups as zg
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters

    kind = name.split("_")[0]
    opts, pins, extra = {}, {}, {}
    spec = dict(golden.SCENARIOS["winter_single_dhw"])
    if kind == "zones":
        k = ZONES[name.split("_")[1]]
        extra["zone_groups"] = tuple(zg.ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=2.0) for i in range(k))
    elif name.startswith("pins"):
        pins["space_pins"] = np.zeros(96)
        if name.endswith("both") or name.endswith("exhausted"):
            pins["dhw_pins"] = np.zeros(96)
    elif kind in ("stops", "clamp"):
        base = {"coil": "wood_coil", "2z": "winter_two_zone_dhw", "nodhw": "winter_single_no_dhw"}.get(name.split("_")[-1], "winter_single_dhw")
        spec = dict(golden.SCENARIOS[base])
    elif kind == "buffer":
        spec = dict(golden.SCENARIOS["valve_storage_small_tank"])
        spec["config_overrides"] = {**spec.get("config_overrides", {}), "buffer_tank_volume": 60.0, "buffer_max_temperature": 45.0}
    built = golden.make(**spec)
    opt = built["optimizer"]
    if extra:  # the parameters of tests/features_model.py's first solve of a house with zone groups
        opt = HeatPumpOptimizer(ThermalModel(ThermalParameters(dhw_enabled=name.endswith("dhw"), **extra)), opt.config)
    if "stops" in name:
        opt.config.cycling_cost = 0.5
        opt.config.duty_switch_stop_probability = (0.4, 0.4)
        opt.config.duty_switch_off_seconds = (600.0, 600.0)
    if "clamp" in name:
        opt.config.clamp_planned_levels = True
        opt.config.cycling_cost = 0.5
    inputs = solve_inputs(
        initial_state=built["state"], prices=built["prices"], outdoor_temps=built["outdoor"], wind_speeds=built["wind"],
        precipitation=built["rain"], solar_radiation=built["solar"], start_time=golden.START, **pins)
    if name.endswith("exhausted"):  # a hot-water breach every round, as tests/manual_plan.py's test_give_up_is_per_channel forces it
        type(opt)._safety_release_steps = lambda self, *a: ([], [0])
    if name == "reference_cost":
        return whatif.reference_cost(opt, inputs)
    if name == "worker_fallback":  # the shipped fallback: no worker, the solve on an executor thread
        from harness import FakeHass

        async def unusable(*a):
            raise cm.ProcessWorkerUnavailable("none here")
        cm._await_process = unusable
        return asyncio.run(cm._await_optimize(FakeHass(), opt, inputs))
    return opt.optimize(inputs=inputs)


def child(name, perturb):
    from heatpump_optimizer import coordinator, dhw_planner, optimizer as om, whatif
    from heatpump_optimizer.thermal_model import ThermalModel

    sites = _rig.SiteHits()
    sites.start([om, whatif, coordinator])  # before any hook replaces a module's function
    c = {"rows": 0, "steps_batch": 0, "scalar": 0, "dhw_steps": 0}
    grads, cur = [], []
    descents = {"total": 0, "unbatched": 0}
    multi = {}
    n_steps = [0]
    batch, step, dhw_step = ThermalModel.simulate_trajectory_batch, ThermalModel.simulate_step, ThermalModel.simulate_dhw_step
    dhw_only, extend = ThermalModel.simulate_dhw_only, ThermalModel.extend_dhw_temps

    def h_batch(self, initial_state, power_matrix, *a, **k):
        c["rows"] += len(power_matrix)
        c["steps_batch"] += power_matrix.shape[0] * power_matrix.shape[1]
        return batch(self, initial_state, power_matrix, *a, **k)

    def h_step(self, *a, **k):
        c["scalar"] += 1
        return step(self, *a, **k)

    def h_dhw(self, *a, **k):
        c["dhw_steps"] += 1
        return dhw_step(self, *a, **k)
    ThermalModel.simulate_trajectory_batch, ThermalModel.simulate_step, ThermalModel.simulate_dhw_step = h_batch, h_step, h_dhw

    lock, live = threading.Lock(), {}
    fused = om._fused_value_and_gradient

    def h_fused(batch_objective, bounds, eps):
        fun = fused(batch_objective, bounds, eps)
        free = sum(lo < hi for lo, hi in bounds)

        def counted(x, *a):
            with lock:  # below 64 variables the starts run beside each other and share one batch: judge the overlap as a whole
                if not live:
                    live.update(rows=c["rows"], scalar=c["scalar"], n=0, on=0)
                live["n"] += 1
                live["on"] += 1
            try:
                return fun(x, *a)
            finally:
                with lock:
                    live["on"] -= 1
                    if not live["on"]:
                        each = (c["rows"] - live["rows"] + (c["scalar"] - live["scalar"]) / len(x)) / live["n"]
                        grads.extend([(each, free, len(x), live["n"])] * live["n"])
                        live.clear()
        return counted
    om._fused_value_and_gradient = h_fused

    scoped = om._scoped_minimize

    def h_scoped(*a, **k):
        descents["total"] += 1
        if k.get("jac") is not True:
            descents["unbatched"] += 1
            r0, s0 = c["rows"], c["scalar"]
            res = scoped(*a, **k)
            grads.append(((c["rows"] - r0 + (c["scalar"] - s0) / len(a[1])) / max(res.njev, 1), len(a[1]), len(a[1]), "scipy"))
            return res
        return scoped(*a, **k)
    om._scoped_minimize = h_scoped

    ms = om._multi_start_minimize

    def h_ms(*a, **k):
        f = sys._getframe(1)
        while f.f_code.co_filename.endswith("sse_per_gradient.py"):
            f = f.f_back
        multi[f.f_code.co_name] = multi.get(f.f_code.co_name, 0) + 1
        return ms(*a, **k)
    om._multi_start_minimize = h_ms

    planner = {}
    depth = [0]

    def wrap(cls, attr):
        fn = vars(cls)[attr]
        if not isinstance(fn, types.FunctionType) or attr.startswith("__"):
            return

        def timed(self, *a, **k):
            outer = depth[0] == 0
            depth[0] += 1
            t0, s0 = time.thread_time(), c["dhw_steps"]
            try:
                return fn(self, *a, **k)
            finally:
                depth[0] -= 1
                row = planner.setdefault(attr, [0, 0, 0.0, 0.0])
                row[0] += 1
                row[1] += c["dhw_steps"] - s0
                if outer:
                    row[2] += time.thread_time() - t0
        setattr(cls, attr, timed)
    for attr in list(vars(dhw_planner.DhwPlanner)):
        wrap(dhw_planner.DhwPlanner, attr)

    if perturb == "nobatch":
        om._bounds_supported_by_batch = lambda bounds: False
    t0 = time.thread_time()
    kind, _, key = name.partition(":")
    if kind == "golden":
        import golden
        try:
            golden.capture(key, golden.SCENARIOS[key])
        except SystemExit:
            pass
    elif kind == "stress":
        import stress
        combo = next(x for x in stress.sweep_combinations() if x["label"] == key)
        stress.build_case(**{k: v for k, v in combo.items() if k != "label"})
    else:
        run_extra(key)
    cpu = time.thread_time() - t0
    per = [g[0] for g in grads]
    over = [g for g in grads if g[0] > g[1] + 1.5]  # half a row: beside others, a start that ended scores its end in the shared batch
    steps = max((g[2] for g in grads), default=0)
    in_rows = sum(per)
    out_rows = c["rows"] + c["scalar"] / max(steps, 1) - in_rows
    print("CHILD " + json.dumps({
        "name": name, "steps": steps, "gradients": len(grads), "max": max(per, default=0), "mean": in_rows / max(len(per), 1), "over_floor": len(over),
        "over_ex": over[:2], "unbatched": descents["unbatched"], "descents": descents["total"], "multi": multi, "outside": out_rows,
        "dhw_steps": c["dhw_steps"], "cpu": cpu, "planner_cpu": sum(r[2] for r in planner.values()),
        "planner": {k: r[:2] for k, r in sorted(planner.items(), key=lambda kv: -kv[1][1])[:8]}, "sites": sites.by_row()}))


def main():
    args = sys.argv[1:]
    opt = lambda f, d: args[args.index(f) + 1] if f in args else d
    if "--child" in args:
        return child(opt("--child", ""), opt("--perturb", ""))
    todo = names()
    if "--only" in args:
        todo = [n for n in todo if n.split(":", 1)[1] in opt("--only", "").split(",")]

    def one(name):
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--child", name, "--perturb", opt("--perturb", "")], capture_output=True, text=True)
        line = next((l for l in p.stdout.splitlines() if l.startswith("CHILD ")), None)
        return json.loads(line[6:]) if line else {"name": name, "error": p.stderr[-600:]}
    with ThreadPoolExecutor(int(opt("--jobs", "3"))) as pool:
        rows = list(pool.map(one, todo))
    sites = {}
    for r in rows:
        if "error" in r:
            print("ERROR", r["name"], r["error"])
            continue
        for k, v in r["sites"].items():
            sites.setdefault(k, []).append((v, r["name"])) if v else sites.setdefault(k, [])
        print(f"CASE {r['name']:42s} n={r['steps']:3d} grads={r['gradients']:5d} max={r['max']:.4g} mean={r['mean']:.4g} over={r['over_floor']} unbatched={r['unbatched']}/{r['descents']} "
              f"ms={r['multi']} outside={r['outside']:.0f} dhw_steps={r['dhw_steps']} planner_cpu={r['planner_cpu']:.3f}/{r['cpu']:.3f}s {r['planner']}")
        if r["over_ex"]:
            print("   OVER", r["over_ex"])
    good = [r for r in rows if "error" not in r]
    for k, v in sorted(sites.items()):
        print(f"SITE {len(v):3d} cases {sum(x[0] for x in v):7d} hits | {k} | {v[0][1] if v else 'NOT REACHED'}")
    day = [r for r in good if r["steps"] == 96]
    _rig.result("cases", len(good), "count")
    _rig.result("gradients", sum(r["gradients"] for r in good), "count")
    _rig.result("max_rows_per_gradient_96", max((r["max"] for r in day), default=0), "sse")
    _rig.result("gradients_over_free_plus_one", sum(r["over_floor"] for r in good), "count")
    _rig.result("descents_unbatched", sum(r["unbatched"] for r in good), "count")
    _rig.result("sites_reached", sum(bool(v) for v in sites.values()), f"of_{len(sites)}")
    dhw = [r["planner_cpu"] / r["cpu"] for r in good if r["dhw_steps"]]
    if dhw:
        _rig.result("dhw_planner_cpu_share_max", max(dhw), "1")
        _rig.result("dhw_planner_cpu_share_median", sorted(dhw)[len(dhw) // 2], "1")
        _rig.result("dhw_steps_per_solve_max", max(r["dhw_steps"] for r in good), "count")
    _rig.footer()


if __name__ == "__main__":
    main()
