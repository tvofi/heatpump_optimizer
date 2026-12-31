"""plant_faults.py REPO SHA: is the combi plant of tests/house_plant.py independent of the planner? Faults go into PRODUCTION code, one worktree each;
then the four curated combi houses (run_curated_house) and both self-tests. A fault is caught by a house's reason that the null does not have, or by a self-test."""
import concurrent.futures as cf, json, os, re, shutil, subprocess, sys, tempfile
repo, sha = sys.argv[1:3]; P = "custom_components/heatpump_optimizer/thermal_model.py"
F = [("null", None, None, "-"),
     ("planner believes a charge gives half as much again", "d_temp = (heat_in_kw - draw", "d_temp = (1.5 * heat_in_kw - draw", "planner only"),
     ("planner believes taps draw half", "    draw = draw_nominal_kw * dhw_draw_scale(", "    draw = 0.5 * draw_nominal_kw * dhw_draw_scale(", "planner only"),
     ("planner believes the hot part never cools and taps draw nothing", "d_temp = (heat_in_kw - draw - store.ua_kw_per_c", "d_temp = (heat_in_kw - 0.0 * draw - 0.0 * store.ua_kw_per_c", "planner only"),
     ("hot part twice as large", "return self.dhw_tank_volume * WATER_SPECIFIC_HEAT", "return 2.0 * self.dhw_tank_volume * WATER_SPECIFIC_HEAT", "shared"),
     ("tap as warm as the store, no exchanger", "if self.effectiveness == 1.0:\n            return store_c\n        return self.inlet_c", "if True:\n            return store_c\n        return self.inlet_c", "shared"),
     ("exchanger stated at 0.85 read as 1", 'return {"one_store": True, "dhw_effectiveness": eps,', 'return {"one_store": True, "dhw_effectiveness": 1.0,', "shared"),
     ("tap minimum read 8 K lower on a combi store", 'return {"one_store": True, "dhw_effectiveness": eps,', 'return {"one_store": True, "dhw_min_temp": float(values.get("dhw_min_temp", 45.0)) - 8.0, "dhw_effectiveness": eps,', "shared"),
     ("half of each hot-water charge booked to the lower part", 'share = 0.0 if raw_share is None else', 'share = 0.5 if raw_share is None else', "shared"),
     ("tank set point without its margin", "return self._one_store_limit(max(self.dhw_setpoint, inlet + (self.dhw_min_temp + const.COMBI_TAP_MARGIN_K - inlet)", "return self._one_store_limit(max(self.dhw_setpoint - 8.0, 0.0 * inlet + 0.0 * (self.dhw_min_temp + const.COMBI_TAP_MARGIN_K - inlet)", "shared")]
IDS = ["stv_store_combi_internal_coil", "stv_store_combi_tank_in_tank", "stv_store_combi_hybrid", "edge_stv_combi_external_station"]
RUN = r'''
import sys, json; sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import setup_outcomes as so
h = next(h for h in so.load_curated_fixtures()["houses"] if h["id"] == sys.argv[1]); r = so.run_curated_house(h, do_twin=False)
print("@@" + json.dumps(so._realistic_failure_reasons(r)))
'''
env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
def job(a):
    d, what = a
    c = [sys.executable, "-c", RUN, what] if what in IDS else [sys.executable, f"tests/{what}.py", "--self-test"]
    o = subprocess.run(c, cwd=d, capture_output=True, text=True, env=env, timeout=1200); t = o.stdout
    if what in IDS:
        z = [x for x in t.splitlines() if x[:2] == "@@"]; return "; ".join(json.loads(z[0][2:])) or "ok" if z else "ERROR " + o.stderr.strip().splitlines()[-1][:160]
    return "ok" if o.returncode == 0 else "RED: " + " | ".join(x[5:110] for x in t.splitlines() if x[:5] == "FAIL " and "house=0" not in x and "breadth_000" not in x)[:420] + (" " + o.stderr.strip().splitlines()[-1][:160] if o.stderr.strip() else "")
trees = []
for name, a, b, kind in F:
    d = tempfile.mkdtemp(); shutil.rmtree(d); subprocess.run(["git", "-C", repo, "worktree", "add", "-q", "--detach", d, sha], check=True)
    if a:
        t = open(f"{d}/{P}").read(); assert t.count(a) == 1, (name, t.count(a)); open(f"{d}/{P}", "w").write(t.replace(a, b))
    trees.append(d)
W = IDS + ["house_plant", "setup_outcomes"]
with cf.ThreadPoolExecutor(4) as ex:
    fut = [[ex.submit(job, (d, w)) for w in W] for d in trees]
    for (name, _, _, kind), row in zip(F, fut):
        print(f"\n## {name} [{kind}]", flush=True)
        for w, f in zip(W, row):
            try: print(f"  {w}: {f.result()}", flush=True)
            except Exception as e: print(f"  {w}: {type(e).__name__} {str(e)[:120]}", flush=True)
for d in trees: subprocess.run(["git", "-C", repo, "worktree", "remove", "--force", d])
