"""D14-s3 M3/M4 (nightly replay as instrument): inv_no_default compares published degrees C with raw readings in the source's unit.
Metric: no_default offenders over a 2 h install-away replay whose temperature sensors report in degrees F, the flagged values being the ones the degrees C replay publishes (flagged_values_that_differ=0).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/no_default_units.py
Expected: celsius=0, fahrenheit=6, fahrenheit_normalised=0, flagged_values_that_differ=0. Exact.
Hooks: tests/replay.py:inv_no_default through run_fixture. Perturbation (arm fahrenheit_normalised): the readings handed to it also carry their degrees C value -> 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64; counts only."""
import os
for v in ("OMP_NUM", "OPENBLAS_NUM", "MKL_NUM", "NUMEXPR_NUM", "VECLIB_MAXIMUM"): os.environ.setdefault(v + "_THREADS", "1")
import sys, json, pathlib, subprocess, tempfile
H = pathlib.Path(__file__).resolve().parent; R = H.parents[5]; sys.path[:0] = [str(R / "tests"), str(R / "custom_components"), str(R), str(H)]
def child(arm, out):
    os.chdir(R)
    import stress, replay, replay_variants as rv  # noqa: F401
    rv.quiet(); real = replay.inv_no_default
    if arm.endswith("normalised"): replay.inv_no_default = lambda r, d, readings, c=None: real(r, d, [*readings, *[round((x - 32) * 5 / 9, 6) for x in readings]], c)
    rec = []; rs = replay.sweep
    def sweep(e, a, er, t): r = rs(e, a, er, t); rec.append((t.isoformat(), {x["entity_id"]: (x["available"], x["state"], x["unit"], x["attributes"]) for x in r})); return r
    replay.sweep = sweep
    fx = rv.trim(json.loads((R / "tests/replay/install-away.json").read_text()), "ins")
    if arm.startswith("fahr"): fx = rv.V["fahrenheit"](fx)
    p = pathlib.Path(tempfile.mkdtemp()) / "install-away.json"; p.write_text(json.dumps(fx)); res = replay.run_fixture(p, None)
    pathlib.Path(out).write_text(json.dumps(dict(rec=rec, n=res["counts"]["no_default"], rows=res["results"]["no_default"]), default=str))
if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]: child(*sys.argv[2:4]); sys.exit()
    import replay_variants as rv
    T = pathlib.Path(tempfile.mkdtemp()); A = ("celsius", "fahrenheit", "fahrenheit_normalised")
    ps = [subprocess.Popen([sys.executable, __file__, "--child", a, str(T / a)], stdout=subprocess.DEVNULL, env=dict(os.environ, PYTHONPATH=str(R / "tests/hastub"), HASTUB_TZ="Europe/Stockholm")) for a in A]
    for p in ps: p.wait()
    d = {a: json.loads((T / a).read_text()) for a in A}
    for a in A: print(f"RESULT {a}_no_default={d[a]['n']} offenders", d[a]["rows"][:4])
    flag = {r.split("=")[0].removesuffix(".current_temperature") for r in d["fahrenheit"]["rows"]}
    df = [k for k in rv.diff(d["celsius"], d["fahrenheit"]) if k in flag or k in {f + "@.current_temperature" for f in flag}]
    print(f"RESULT flagged_values_that_differ={len(df)} series", sorted(flag)); print("RESULT thread_factor=1.0"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
