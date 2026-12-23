"""REVIEWER's targeted mutants on the delta's production lines; each in its own copy, driven by plan_slice.py."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.expanduser("~"); W = H + "/wt"; P = "custom_components/heatpump_optimizer/"
M = {
 "control": None,
 "key_ignored": ("whatif.py", "kept[0] is anchor and kept[1] == key:", "kept[0] is anchor:"),
 "anchor_ignored": ("whatif.py", "kept is not None and kept[0] is anchor and kept[1] == key:", "kept is not None and kept[1] == key:"),
 "digest_inputs_only": ("whatif.py", "pickle.dumps(job, pickle", "pickle.dumps(job[1:], pickle"),
 "digest_optimizer_only": ("whatif.py", "pickle.dumps(job, pickle", "pickle.dumps(job[:1], pickle"),
 "nokey_kept": ("whatif.py", "None if key is None else (anchor, key, live)", "(anchor, key, live)"),
 "error_escapes": ("whatif.py", "except (pickle.PicklingError, TypeError, AttributeError) as err:", "except ZeroDivisionError as err:"),
 "never_reuse": ("whatif.py", "live = kept[2]", "live = await solve(job)"),
 "states_empty": ("quiet_windows.py", "return {eid: get_state(eid) for eid in sorted(ids)}", "return {}"),
 "snapshot_dropped": ("coordinator.py", "held_start, snapshot=snap)", "held_start)"),
 "floors_uncapped": ("whatif.py", "np.asarray(np.minimum(self.mold_floors, float(target_cap)))", "np.asarray(self.mold_floors)"),
}
def one(k):
    d = f"{H}/mt/{k}"; shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(W, d, ignore=shutil.ignore_patterns(".git", "node_modules"))
    if M[k]:
        f, a, b = M[k]; s = open(f"{d}/{P}{f}").read()
        if s.count(a) != 1: return k, f"ANCHOR count {s.count(a)}"
        open(f"{d}/{P}{f}", "w").write(s.replace(a, b))
    r = subprocess.run([sys.executable, H + "/ev/harness/plan_slice.py"], cwd=d, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "tests/hastub"}, timeout=1500)
    bad = [l.strip()[:170] for l in r.stdout.splitlines() if "FAIL" in l]
    shutil.rmtree(d, ignore_errors=True)
    return k, f"rc={r.returncode} " + (" | ".join(bad) or r.stderr[-300:].replace("\n", " ") if r.returncode else "SURVIVED/PASS")
with ThreadPoolExecutor(3) as ex:
    for k, v in ex.map(one, M): print(k, "->", v, flush=True)
