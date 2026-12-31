"""D9.M1 solves_per_cycle, priced by B1: the CPU of one full solve, by house shape.

Metric: process CPU of one ``HeatPumpOptimizer.optimize`` (one cycle's main solve, no
work budget, as every cycle's until a worker was killed at 1800 s) over
``tests/stress.py:reference_solve``'s, and x F = 5 against B1's 60 Pi s; beside it the
gradients (``_fused_value_and_gradient`` evaluations), the L-BFGS-B runs, and the
sub-steps one 15 min step is cut into (``zone_physics.nzone_substeps``), which are exact counts.
Key: CPU delivered per solve, and the counts whose product it is, not the configuration.
Hooks: optimizer:HeatPumpOptimizer.optimize, _fused_value_and_gradient, _scoped_minimize; zone_physics:nzone_substeps.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/solve_cpu.py --group tank|coil [--jobs 2]
Perturbation: tank: buffer_tank_volume (the sub-steps and the CPU fall as it grows; 750 l is the null arm);
coil: the start price and the learned stop taken away (priced_none is the null arm).
Expected: tank.l35 n_sub=9, grads=925, cpu_pi_s_at_F5 198; coil.wood_coil_start_stop grads=3045, runs=91, cpu_pi_s_at_F5 152
(priced_none: 530, 18, 26). Counts exact; CPU +-25 %, provisional.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core cloud x86-64 container.
"""
import _rig
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

TANK = [("l35", 35.0), ("l60", 60.0), ("l100", 100.0), ("l200", 200.0), ("l300", 300.0), ("l500", 500.0), ("l750", 750.0)]
COIL = [(f"{h}_{p}", (h, p)) for h in ("wood_coil", "winter_two_zone_dhw", "winter_single_dhw") for p in ("priced_none", "start", "start_stop", "clamp", "clamp_stop")]


def child(group, name):
    import statistics
    import golden
    from profiles import solve_inputs
    from stress import reference_solve
    from heatpump_optimizer import optimizer as om, zone_physics as zp
    counts = {"grads": 0, "runs": 0, "n_sub": 0}
    fused, scoped, substeps = om._fused_value_and_gradient, om._scoped_minimize, zp.nzone_substeps

    def h_fused(*a):
        fun = fused(*a)

        def one(x, *b):
            counts["grads"] += 1
            return fun(x, *b)
        return one

    def h_scoped(*a, **k):
        counts["runs"] += 1
        return scoped(*a, **k)

    def h_sub(*a, **k):
        n = substeps(*a, **k)
        counts["n_sub"] = max(counts["n_sub"], n)
        return n
    om._fused_value_and_gradient, om._scoped_minimize, zp.nzone_substeps = h_fused, h_scoped, h_sub
    if group == "tank":
        spec = dict(golden.SCENARIOS["valve_storage_small_tank"])
        spec["config_overrides"] = {**spec["config_overrides"], "buffer_tank_volume": dict(TANK)[name]}
        built = golden.make(**spec)
    else:
        house, price = dict(COIL)[name]
        built = golden.make(**golden.SCENARIOS[house])
        cfg = built["optimizer"].config
        if price != "priced_none":
            cfg.cycling_cost = 0.5
        if price.endswith("stop"):
            cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = (0.4, 0.4), (600.0, 600.0)
        if price.startswith("clamp"):
            cfg.clamp_planned_levels = True
    inputs = solve_inputs(initial_state=built["state"], prices=built["prices"], outdoor_temps=built["outdoor"], wind_speeds=built["wind"],
                          precipitation=built["rain"], solar_radiation=built["solar"], start_time=golden.START)
    reference_solve()
    ref = [reference_solve()[1] for _ in range(5)]
    t, own = time.process_time(), time.thread_time()
    result = built["optimizer"].optimize(inputs=inputs)
    cpu, own = (time.process_time() - t) * 1e3, (time.thread_time() - own) * 1e3
    ref = statistics.median(ref + [reference_solve()[1] for _ in range(5)])
    print("CHILD " + json.dumps({"name": name, "cpu": cpu, "ref": ref, "status": str(result.status), "spent": result.work_spent, "thread": cpu / own, **counts}))


def main():
    args = sys.argv[1:]
    opt = lambda f, d: args[args.index(f) + 1] if f in args else d
    group = opt("--group", "tank")
    if "--child" in args:
        return child(group, opt("--child", ""))
    names = [n for n, _ in (TANK if group == "tank" else COIL)]

    def one(name):
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--group", group, "--child", name], capture_output=True, text=True)
        line = next((l for l in p.stdout.splitlines() if l.startswith("CHILD ")), None)
        return json.loads(line[6:]) if line else {"name": name, "error": p.stderr[-500:]}
    with ThreadPoolExecutor(int(opt("--jobs", "2"))) as pool:
        rows = list(pool.map(one, names))
    for r in rows:
        if "error" in r:
            print("ERROR", r["name"], r["error"])
            continue
        n = f"{group}.{r['name']}"
        _rig.result(n + ".cpu_ref", r["cpu"] / r["ref"], "reference_solves")
        _rig.result(n + ".cpu_pi_s_at_F5", 5 * r["cpu"] / 1e3, "s")
        for key in ("grads", "runs", "n_sub"):
            _rig.result(f"{n}.{key}", r[key], "count")
        _rig.result(n + ".ms_per_gradient", r["cpu"] / max(r["grads"], 1), "ms")
        print("STATUS", n, r["status"], "work units", round(r["spent"]))
    good = [r for r in rows if "error" not in r]
    _rig.result("solve_thread_factor_max", max(r["thread"] for r in good), "1")
    _rig.result(f"{group}.cases_over_B1", sum(5 * r["cpu"] / 1e3 > 60 for r in good), f"of_{len(good)}")
    _rig.footer()


if __name__ == "__main__":
    main()
