import sys, subprocess, hashlib, os
from pathlib import Path
wt, drv = sys.argv[1], sys.argv[2]
f = Path(wt, "tests/env_drift.py"); orig = f.read_text(); h0 = hashlib.sha256(orig.encode()).hexdigest()
M = {
 "M6 break->continue": ("            break\n        out.append(sha)", "            continue\n        out.append(sha)"),
 "M7 cache_lookup candidates->[ref_sha]": ("repo, directory, key_inputs, baseline_candidates(repo, ref_sha))", "repo, directory, key_inputs, [ref_sha])"),
 "M8 --cache-keys shas->[ref_sha]": ("shas = baseline_candidates(repo, ref_sha) if", "shas = [ref_sha] if"),
 "M9 key_inputs=hit_inputs->pass": ("        key_inputs = hit_inputs\n", "        pass\n"),
 "M10 select drops base": ("plan = closure.select(files, base)", "plan = closure.select(files)"),
 "M11 main() bypasses cache_lookup": ("""                key_inputs, key, entry_path, cached_baseline, why_not = cache_lookup(
                    repo, directory, ref_sha, everything)""", """                key_inputs = cache_key_inputs(repo, ref_sha, everything)
                key = cache_key(key_inputs)
                entry_path = cache_entry_path(directory, key)
                cached_baseline, why_not = cache_load(entry_path, key)"""),
 "M12 closure-entry guard removed": ("    if (here or {}).get(DRIFT_SELF) != (there or {}).get(DRIFT_SELF):\n        return out\n", ""),
 "M13 limit ignored": ('f"--max-count={limit}", ref_sha', 'ref_sha'),
 "M14 capture_reaches mode check dropped": ('return plan["mode"] != "scoped" or DRIFT_SELF in plan["run"]', 'return DRIFT_SELF in plan["run"]'),
 "M15 empty-diff guard dropped": ("files and reaches(files", "reaches(files"),
 "M16 cache_resolve hit returns ref inputs": ("return sha, at, key, payloads, \"\"", "return sha, inputs, key, payloads, \"\""),
}
for name, (a, b) in M.items():
    n = orig.count(a)
    if n != 1: print(f"{name}: NOT APPLIED (count {n})"); continue
    f.write_text(orig.replace(a, b))
    try:
        r = subprocess.run([sys.executable, drv, wt], capture_output=True, text=True, timeout=200,
                           env={**os.environ, "PYTHONPATH": "tests/hastub"}, cwd=wt)
        fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
        tail = (r.stdout + r.stderr).strip().splitlines()[-1:] 
        print(f"{name}: {'KILLED' if r.returncode else 'SURVIVED'} rc={r.returncode} {fails[:1] or tail}")
    finally:
        f.write_text(orig)
print("restored", hashlib.sha256(f.read_text().encode()).hexdigest() == h0)
