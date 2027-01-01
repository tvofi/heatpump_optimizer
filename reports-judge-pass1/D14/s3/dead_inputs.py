"""D14-s3 M3 N-dead-input: which option keys move nothing on the replayed day.
Metric: count of const.CONF_* keys with a scalar value or default whose perturbation changes 0 published series and 0 solver parameters.
Hooks: coordinator:HeatPumpOptimizerCoordinator._async_update_data via tests/replay.py:run_fixture.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/dead_inputs.py [shards]
Null control: key `__none__` (no change) must move 0 series. Perturbation: the key's value (x1.3, or a flip for a bool).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64 4 cores; counts only.
A key that moves nothing is a CANDIDATE: its feature may be off in both fixtures; the report dispositions it."""
import os
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"): os.environ.setdefault(v + "_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import sys, json, pathlib, subprocess, tempfile, copy
from datetime import datetime, timedelta
H = pathlib.Path(__file__).resolve().parent; R = H.parents[5]
OUT = H / "dead_inputs.results.jsonl"
FX = {"ins": ("install-away", 0.25, 2.0), "syn": ("synthetic-dhw-only", 0.5, 13.0)}

def keys(const):
    d = {}
    for n in dir(const):
        if n.startswith("CONF_") and isinstance(getattr(const, n), str):
            d[getattr(const, n)] = getattr(const, "DEFAULT_" + n[5:], None)
    return d

def shard(i, n):
    sys.path[:0] = [str(R / "tests"), str(R / "custom_components"), str(R), str(H)]
    os.chdir(R)
    import stress, replay, replay_variants as rv  # noqa: F401
    rv.quiet()
    from heatpump_optimizer import const
    from homeassistant.helpers import storage
    done = {(r["fx"], r["key"]) for r in map(json.loads, OUT.read_text().splitlines())} if OUT.exists() else set()
    real = replay.sweep; rec = []
    def sweep(e, a, errs, t):
        r = real(e, a, errs, t); rec.append((t.isoformat(), {x["entity_id"]: (x["available"], x["state"], x["unit"], x["attributes"]) for x in r})); return r
    replay.sweep = sweep
    def go(fx):
        rec.clear(); storage._DISK.clear()
        p = pathlib.Path(tempfile.mkdtemp(prefix="di-")) / "f.json"; p.write_text(json.dumps(fx))
        res = replay.run_fixture(p, None)
        return json.loads(json.dumps(dict(rec=rec), default=str)), res["results"]["cycle"]
    for s, (name, hours, off) in FX.items():
        fx = json.loads((R / "tests/replay" / f"{name}.json").read_text()); fx["controls"] = {}
        a = datetime.fromisoformat(fx["window"]["start"]) + timedelta(hours=off)
        fx["window"] = {"start": a.isoformat(), "end": (a + timedelta(hours=hours)).isoformat()}
        cfg = {**fx["entry"]["data"], **fx["entry"]["options"]}
        K = keys(const); todo = ["__none__"] + [k for k in sorted(K) if isinstance(cfg.get(k, K[k]), (int, float, bool)) and cfg.get(k, K[k]) is not None]
        todo = [k for j, k in enumerate(todo) if j % n == i and (s, k) not in done]
        if not todo: continue
        base, _ = go(fx)
        for k in todo:
            f = copy.deepcopy(fx); v = cfg.get(k, K.get(k))
            if k != "__none__":
                w = (not v) if isinstance(v, bool) else (v * 1.3 if v else 1.0)
                f["entry"]["options"][k] = w
            else: w = None
            try: d, errs = go(f); row = dict(fx=s, key=k, was=v, now=w, moved=len(rv.diff(base, d)), errs=errs[:1])
            except Exception as e: row = dict(fx=s, key=k, was=v, now=w, moved=-1, errs=[f"{type(e).__name__}: {e}"[:200]])
            with open(OUT, "a") as fh: fh.write(json.dumps(row) + "\n")
            print("CELL", json.dumps(row)[:200], flush=True)

if __name__ == "__main__":
    if sys.argv[1:2] == ["--shard"]: shard(int(sys.argv[2]), int(sys.argv[3])); sys.exit()
    if sys.argv[1:2] != ["--report"]:
        n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
        e = dict(os.environ, HASTUB_TZ="Europe/Stockholm", PYTHONPATH=str(R / "tests/hastub"), PYTHONHASHSEED="0")
        ps = [subprocess.Popen([sys.executable, __file__, "--shard", str(i), str(n)], env=e) for i in range(n)]
        print("shards rc", [p.wait() for p in ps])
    rows = [json.loads(l) for l in OUT.read_text().splitlines()]
    m = {}
    for r in rows: m.setdefault(r["key"], {})[r["fx"]] = r["moved"]
    dead = [k for k, v in m.items() if len(v) == 2 and all(x == 0 for x in v.values()) and k != "__none__"]
    print(f"RESULT keys={len(m) - 1} keys"); print(f"RESULT null_moved={m.get('__none__')} series")
    print(f"RESULT unmoved_keys={len(dead)} keys", sorted(dead)); print("RESULT errored", [(r["fx"], r["key"], r["errs"]) for r in rows if r["moved"] < 0])
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
