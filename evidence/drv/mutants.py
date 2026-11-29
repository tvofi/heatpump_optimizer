"""Apply each mutant to tests/env_drift.py in the worktree argv[1], run the block driver, restore."""
import subprocess, sys, pathlib, hashlib
wt = pathlib.Path(sys.argv[1]); drv = sys.argv[2]
f = wt / "tests/env_drift.py"; orig = f.read_text()
M = {
 "M1 out.append(sha) -> pass": ("        out.append(sha)\n    return out", "        pass\n    return out"),
 "M2 walk predicate -> False": ("files and reaches(files, _closures_at(repo, sha)):", "False:"),
 "M3 closure guard -> if False": ("    if (here or {}).get(DRIFT_SELF) != (there or {}).get(DRIFT_SELF):", "    if False:"),
 "M4 cache_resolve candidates[:1]": ("    for sha in candidates:", "    for sha in candidates[:1]:"),
 "M5 capture_reaches drops DRIFT_SELF": (' or DRIFT_SELF in plan["run"]', ""),
 "M6 break -> continue": ("        break\n        out.append(sha)", "        continue\n        out.append(sha)"),
 "M7 main(): run lookup uses [ref_sha] only": ("key_inputs, baseline_candidates(repo, ref_sha))", "key_inputs, [ref_sha])"),
 "M8 --cache-keys prints ref only": ('shas = baseline_candidates(repo, ref_sha) if sys.argv[1] == "--cache-keys" else [ref_sha]', "shas = [ref_sha]"),
 "M9 main(): hit keeps ref's key_inputs": ("                    key_inputs = hit_inputs\n", "                    pass\n"),
 "M10 capture_reaches ignores base": ("plan = closure.select(files, base)", "plan = closure.select(files)"),
}
for name, (a, b) in M.items():
    assert orig.count(a) == 1, (name, orig.count(a))
    f.write_text(orig.replace(a, b))
    r = subprocess.run([drv, str(wt)], capture_output=True, text=True)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL") or "Error" in l]
    print(f"{name}: {'KILLED' if r.returncode else 'SURVIVED'} rc={r.returncode}")
    for l in fails: print("    " + l[:200])
    f.write_text(orig)
print("restored:", hashlib.sha256(f.read_bytes()).hexdigest() == hashlib.sha256(orig.encode()).hexdigest())
