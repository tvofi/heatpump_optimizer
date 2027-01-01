"""Plant one mutant per detached tree and run its named script: clean control, both CLAMP_DROP survivors of _start_scale, three pins."""
import json, os, subprocess, sys, time, hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = "51faa806ace7283fed1ef5d0ad53b10b0d581cd1"; top = Path(sys.argv[1]); repo = Path.cwd()
sys.path.insert(0, "tests"); import mutation_table as m
sites = [s for f in ("emitter_learning", "heat_energy", "thermal_learning") for s in m.inventory([repo / f"custom_components/heatpump_optimizer/{f}.py"])]
pins = {}
for f in (repo / "tests/mutation_ledger/killed_by").rglob("*.json"):
    d = json.loads(f.read_text()); pins[d.get("anchor")] = d
E = "custom_components/heatpump_optimizer/emitter_learning.py:"
want = [("clean", None, 0), ("SURVIVOR no-upper", E + "_start_scale CLAMP_DROP e93ad13c", 0), ("SURVIVOR no-lower", E + "_start_scale CLAMP_DROP e93ad13c", 1)]
def first(w): return next(a for a in pins if a and w in a and any(s["anchor"] == a for s in sites))
want += [("PIN", first(w), 0) for w in ("_moved_start GUARD_OFF", "store_heat_kw GUARD_OFF", "_emitter_record_trust BOOLOP")]
def one(i):
    global want
    lab, a, nth = want[i]; t = top / f"m{i}"; subprocess.run(["git", "worktree", "add", "-q", "--detach", str(t), H], check=True)
    script = pins[a]["killed_by"] if a in pins else "tests/features_model.py"; txt = ""
    if a:
        s = [s for s in sites if s["anchor"] == a][nth]; f = t / s["file"]; L = f.read_text().split("\n")
        assert L[s["line"] - 1] == s["old"]; L[s["line"] - 1] = s["new"]; f.write_text("\n".join(L)); txt = s["new"].strip()
    b = time.time(); r = subprocess.run([sys.executable, script], cwd=t, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True); out = r.stdout + r.stderr
    if not (a in pins):
        r2 = subprocess.run([sys.executable, "tests/guard_pins.py"], cwd=t, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True)
        lab += f" [guard_pins rc={r2.returncode}]"
    (top / f"m{i}.log").write_text(out)
    fails = [l.strip()[:170] for l in out.splitlines() if "FAIL" in l]
    print(f"{lab} {a or ''}\n   {txt}\n   {script} rc={r.returncode} {time.time()-b:.0f}s fails={len(fails)}", *fails[:3], f"tail: {out.strip().splitlines()[-1][:150]}", sep="\n      ", flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(lambda i: one(i), range(len(want))))
