"""D9.M1 solves_per_cycle and loop_thread_work: a replayed house through the real coordinator, cycle by cycle.

Metric A: entries into ``optimizer._multi_start_minimize`` and calls of
``HeatPumpOptimizer.optimize`` during one coordinator cycle, split by the
coordinator path that asked (main solve, fuse advisor, price tile, and between
cycles the user what-if and the diagnosis); their CPU over
``tests/stress.py:reference_solve``'s, and B1's 60 Pi s at F = 5.
Metric B: ``time.thread_time()`` of the loop thread over ``_async_update_data``
less every executor job, and over one read of every entity's state and
attributes; B3's 0.5 Pi s at F = 5. ``--profile`` splits it by module (cProfile
inflates it: shares only).
Hooks: optimizer:_multi_start_minimize, HeatPumpOptimizer.optimize;
coordinator:HeatPumpOptimizerCoordinator._async_update_data,
_maybe_run_fuse_advisor, _maybe_refresh_price_tile, async_simulate,
async_diagnose_interval; diagnosis:diagnose_record; tests/replay.py:run_fixture drives.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/cycle_cost.py --fixture synthetic|owner [--heat] [--features [--fuse 20]] [--asks] [--profile] [--set key=json ...] [--cycles N]
``--features`` turns on price tiles, the fuse guard and advisor, the peak guard and tariff,
both circulation pumps, Open-Meteo irradiance and every learner; ``--asks`` adds one user what-if and one diagnosis after each cycle.
Perturbation: --set price_tiles_enabled=false takes the tile's solve out of the owner house's cycle;
--features (tiles, advisor) moves solves per cycle up; --double-loop spins the
loop thread again for the same time and doubles metric B; --maxiter 5 cuts solver CPU.
Expected: --fixture owner --cycles 16: optimize_per_cycle_max=2 exact, solver_cpu_per_cycle_max_pi_s_at_F5 177 (106 with
--set price_tiles_enabled=false); --fixture synthetic --heat --features --fuse 20 --cycles 3: optimize_per_cycle_max=4 exact.
CPU numbers provisional, +-20 %.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core cloud x86-64 container.
"""
import _rig
import cProfile
import json
import os
import pstats
import statistics
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path

ARGS = sys.argv[1:]
opt = lambda f, d: ARGS[ARGS.index(f) + 1] if f in ARGS else d
FEATURES = {
    "price_tiles_enabled": True, "main_fuse_amperes": 20.0, "main_fuse_phases": 3, "fuse_guard_enabled": True,
    "peak_guard_enabled": True, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0,
    "vvc_pump_entity": "switch.vvc", "space_circulation_pump_entity": "switch.space_pump",
    "comfort_learning_enabled": True, "system_identification_enabled": True, "curve_learning_enabled": True,
    "solar_forecast_source": "open_meteo", "confidence_margins_enabled": True, "external_heat_detection_enabled": True,
}


def fixture():
    name = {"owner": "install-away", "synthetic": "synthetic-dhw-only"}[opt("--fixture", "synthetic")]
    data = json.loads(Path(f"tests/replay/{name}.json").read_text())
    if "--features" in ARGS:
        data["entry"]["options"].update(FEATURES)
        if "--fuse" in ARGS:  # amperes on one phase: at 20 the next size down binds the pump, so the advisor solves
            data["entry"]["options"].update(main_fuse_amperes=float(opt("--fuse", "20")), main_fuse_phases=1)
        for pump in ("switch.vvc", "switch.space_pump"):
            data["states"][pump] = [[data["window"]["start"], "off", {}, None]]
    if "--heat" in ARGS:  # the recorded mode serves hot water alone; without the entity both channels are planned
        data["entry"]["data"].pop("heat_pump_mode_entity", None)
    for pair in [ARGS[i + 1] for i, a in enumerate(ARGS) if a == "--set"]:  # --set key=json: any option of the house
        key, value = pair.split("=", 1)
        data["entry"]["options"][key] = json.loads(value)
    if "--cycles" in ARGS:
        step = int(data["entry"]["options"].get("optimization_interval") or data["entry"]["data"].get("optimization_interval") or 30)
        end = datetime.fromisoformat(data["window"]["start"]) + timedelta(minutes=step * int(opt("--cycles", "4")))
        data["window"]["end"] = min(end, datetime.fromisoformat(data["window"]["end"])).isoformat()
    path = Path(tempfile.mkdtemp(prefix="d9s1-")) / f"{name}.json"
    path.write_text(json.dumps(data))
    return path


def main():
    import stress
    import tracemalloc
    tracemalloc.start = lambda *a: None  # the replay traces every other cycle; here every cycle is timed
    tracemalloc.stop = lambda: None
    tracemalloc.get_traced_memory = lambda: (0, 0)
    import replay
    import harness
    from heatpump_optimizer import coordinator as cm, diagnosis, optimizer as om, whatif, zone_physics as zp
    sites = _rig.SiteHits()
    sites.start([om, whatif, cm])
    sys.setprofile_real, sys.setprofile = sys.setprofile, lambda f: None  # and profiles the first

    path_now, cycles, cur = ["between"], [], {}
    fresh = lambda: {"solves": {}, "ms": {}, "solve_cpu": 0.0, "by": {}, "grads": {}, "n_sub": 0, "diag": 0, "exec": 0.0}
    cur.update(fresh())
    C = cm.HeatPumpOptimizerCoordinator

    def labelled(attr, label):
        real = getattr(C, attr)

        async def run(self, *a, **k):
            was, path_now[0] = path_now[0], label
            try:
                return await real(self, *a, **k)
            finally:
                path_now[0] = was
        setattr(C, attr, run)
    labelled("_maybe_run_fuse_advisor", "fuse_advisor")
    labelled("_maybe_refresh_price_tile", "price_tile")
    labelled("async_run_optimization", "main")

    optimize, ms = om.HeatPumpOptimizer.optimize, om._multi_start_minimize

    def h_optimize(self, *a, **k):
        t = time.thread_time()
        inputs = k.get("inputs")
        label = path_now[0] + ("/reference_cost" if getattr(inputs, "instead", None) is not None else "")
        cur["solves"][label] = cur["solves"].get(label, 0) + 1
        try:
            return optimize(self, *a, **k)
        finally:
            cur["solve_cpu"] += time.thread_time() - t
            cur["by"][label] = round(cur["by"].get(label, 0.0) + time.thread_time() - t, 2)
    om.HeatPumpOptimizer.optimize = h_optimize

    def h_ms(*a, **k):
        cur["ms"][path_now[0]] = cur["ms"].get(path_now[0], 0) + 1
        if "--maxiter" in ARGS:
            k["maxiter"] = int(opt("--maxiter", "5"))
        return ms(*a, **k)
    om._multi_start_minimize = h_ms

    fused, substeps = om._fused_value_and_gradient, zp.nzone_substeps

    def h_fused(*a):
        fun = fused(*a)

        def one(x, *b):
            cur["grads"][path_now[0]] = cur["grads"].get(path_now[0], 0) + 1
            return fun(x, *b)
        return one

    def h_sub(*a, **k):
        n = substeps(*a, **k)
        cur["n_sub"] = max(cur["n_sub"], n)
        return n
    om._fused_value_and_gradient, zp.nzone_substeps = h_fused, h_sub

    diagnose = diagnosis.diagnose_record

    def diagnose_record(*a):
        t, s0 = time.thread_time(), cur["ms"].get("diagnose", 0)
        cur["diag"] += 1
        out = diagnose(*a)
        cur["diag_cpu"] = cur.get("diag_cpu", 0.0) + time.thread_time() - t
        return out
    diagnose_record.__module__, diagnose_record.__qualname__ = diagnosis.__name__, "diagnose_record"
    diagnosis.diagnose_record = diagnose_record

    prof = cProfile.Profile(time.thread_time) if "--profile" in ARGS else None
    exec_job = harness.FakeHass.async_add_executor_job

    async def metered(self, func, *args):
        if prof and cur.get("on"):
            prof.disable()
        t = time.thread_time()
        try:
            return await exec_job(self, func, *args)
        finally:
            cur["exec"] += time.thread_time() - t
            if prof and cur.get("on"):
                prof.enable()
    harness.FakeHass.async_add_executor_job = metered

    update = C._async_update_data
    asked = []

    solar_on, _ = _rig.with_open_meteo(C)

    async def cycle(self):
        if "--features" in ARGS:
            solar_on(self)
        cur.clear(); cur.update(fresh())
        cur["on"] = True
        t = time.thread_time()
        if prof:
            prof.enable()
        try:
            data = await update(self)
        finally:
            if prof:
                prof.disable()
            cur["on"] = False
        loop = time.thread_time() - t - cur["exec"]
        if "--double-loop" in ARGS:
            until = time.thread_time() + loop
            while time.thread_time() < until:
                pass
            loop = time.thread_time() - t - cur["exec"]
        cur["loop"] = loop
        cycles.append(dict(cur))
        print(f"LIVE {len(cycles) - 1} optimize={cur['solves']} cpu_s={cur['by']} gradients={cur['grads']} n_sub={cur['n_sub']} solver_cpu={cur['solve_cpu']:.1f}s loop={loop * 1e3:.1f}ms", flush=True)
        if "--asks" in ARGS:
            self.data = data
            for label, ask in (("whatif_user", lambda: self.async_simulate({"target_temperature": 20.0 + len(cycles) % 3}, steady=True)),
                               ("diagnose", self.async_diagnose_interval)):
                cur.clear(); cur.update(fresh())
                path_now[0] = label
                whatif.state_for(self).last_at = None  # each cycle's ask is minutes after the last
                e0, t = cur["exec"], time.thread_time()
                answer = await ask()
                asked.append({"path": label, "error": (answer or {}).get("error") if isinstance(answer, dict) else answer, **cur,
                              "loop": time.thread_time() - t - cur["exec"]})
                path_now[0] = "between"
        return data
    C._async_update_data = cycle

    sweep = replay.sweep

    def read_all(entities, *a):
        n = 0
        t = time.thread_time()
        if prof:
            prof.enable()
        for e in entities:
            try:
                getattr(e, "available", None), getattr(e, "native_value", None), getattr(e, "is_on", None), getattr(e, "extra_state_attributes", None)
                n += 1
            except Exception:
                pass
        if prof:
            prof.disable()
        cycles[-1]["entities"], cycles[-1]["entity_n"] = time.thread_time() - t, n
        return sweep(entities, *a)
    replay.sweep = read_all

    path = fixture()
    stress.reference_solve()
    ref = statistics.median(stress.reference_solve()[1] for _ in range(7)) / 1000.0
    out = replay.run_fixture(path, None)
    bad = out["results"]["cycle"]
    for i, c in enumerate(cycles):
        print(f"CYCLE {i:2d} optimize={c['solves']} multi_start={c['ms']} solver_cpu={c['solve_cpu']:.3f}s ({c['solve_cpu'] / ref:.1f} ref) loop={c['loop'] * 1e3:.1f}ms entities={c.get('entities', 0) * 1e3:.1f}ms/{c.get('entity_n')}")
    for a in asked:
        print(f"ASK {a['path']} optimize={a['solves']} multi_start={a['ms']} diag={a['diag']} cpu={a['solve_cpu'] + a.get('diag_cpu', 0):.4f}s loop={a['loop'] * 1e3:.1f}ms error={a['error']}")
    print("CYCLE_ERRORS", len(bad), bad[:3])
    n = [sum(c["solves"].values()) for c in cycles]
    warm = cycles[1:] or cycles
    _rig.result("cycles", len(cycles), "count")
    _rig.result("reference_solve_cpu_ms", ref * 1e3, "ms")
    _rig.result("optimize_per_cycle_max", max(n), "count")
    _rig.result("optimize_per_cycle_mean", statistics.mean(n), "count")
    _rig.result("multi_start_per_cycle_max", max(sum(c["ms"].values()) for c in cycles), "count")
    over = [c for c in cycles if 5 * c["solve_cpu"] > 60]
    _rig.result("cycles_over_B1", len(over), f"of_{len(cycles)}")
    solo = [c for c in cycles if set(c["by"]) == {"main"}]
    if solo:
        _rig.result("main_alone_pi_s_at_F5_max", 5 * max(c["solve_cpu"] for c in solo), "s")
    _rig.result("solver_cpu_per_cycle_max_ref", max(c["solve_cpu"] for c in cycles) / ref, "reference_solves")
    _rig.result("solver_cpu_per_cycle_max_pi_s_at_F5", 5 * max(c["solve_cpu"] for c in cycles), "s")
    for name, per in (("loop_update", [c["loop"] for c in warm]), ("loop_entities", [c.get("entities", 0.0) for c in warm]),
                      ("loop_total", [c["loop"] + c.get("entities", 0.0) for c in warm])):
        _rig.result(f"{name}_ms_median", statistics.median(per) * 1e3, "ms")
        _rig.result(f"{name}_ms_max", max(per) * 1e3, "ms")
    _rig.result("loop_total_pi_s_at_F5_max", 5 * max(c["loop"] + c.get("entities", 0.0) for c in warm), "s")
    for label in sorted({a["path"] for a in asked}):
        mine = [a for a in asked if a["path"] == label]
        _rig.result(f"{label}.optimize_max", max(sum(a["solves"].values()) for a in mine), "count")
        _rig.result(f"{label}.errors", sum(a["error"] is not None for a in mine), "count")
        _rig.result(f"{label}.cpu_max_ref", max(a["solve_cpu"] + a.get("diag_cpu", 0.0) for a in mine) / ref, "reference_solves")
        _rig.result(f"{label}.loop_ms_max", max(a["loop"] for a in mine) * 1e3, "ms")
    for row, hits in sorted(sites.by_row().items()):
        if hits:
            print(f"SITE {hits:6d} | {row}")
    if prof:
        own, cum = {}, {}
        stats = pstats.Stats(prof).stats
        for (file, _, fn), (_, _, tot, cumt, _) in stats.items():
            key = os.path.basename(file) if "heatpump_optimizer" in file else "(outside)"
            own[key] = own.get(key, 0.0) + tot
        files = sorted(p.name for p in Path("custom_components/heatpump_optimizer").glob("*.py"))
        total = sum(own.values())
        for f in sorted(files, key=lambda f: -own.get(f, 0.0)):
            print(f"MODULE {f:32s} {own.get(f, 0.0) / len(cycles) * 1e3:9.3f} ms/cycle {own.get(f, 0.0) / total:7.2%}")
        print(f"MODULE (outside) {own.get('(outside)', 0) / len(cycles) * 1e3:9.3f} ms/cycle")
        top = sorted(((v[3], os.path.basename(k[0]), k[2], v[0]) for k, v in stats.items() if "heatpump_optimizer" in k[0]), reverse=True)[:45]
        for cumt, file, fn, calls in top:
            print(f"TOP {cumt / len(cycles) * 1e3:9.3f} ms/cycle cum {file}:{fn} calls/cycle={calls / len(cycles):.1f}")
        _rig.result("modules_on_loop_thread", sum(1 for f in files if own.get(f)), f"of_{len(files)}")
    _rig.footer()


if __name__ == "__main__":
    main()
