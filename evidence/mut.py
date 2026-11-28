import sys, subprocess, shutil
F="tests/env_drift.py"; O=sys.argv[1]; B=sys.argv[2]
src=open(O).read()
M={
"M1 append->pass": ("        out.append(sha)\n    return out", "        pass\n    return out"),
"M2 reaches->False": ("files and reaches(files, _closures_at(repo, sha))", "False"),
"M3 guard off": ("if (here or {}).get(DRIFT_SELF) != (there or {}).get(DRIFT_SELF):", "if False:"),
"M4 candidates[:1]": ("    for sha in candidates:", "    for sha in candidates[:1]:"),
"M5 drop DRIFT_SELF": ('return plan["mode"] != "scoped" or DRIFT_SELF in plan["run"]', 'return plan["mode"] != "scoped"'),
"X1 break->continue": ("            break\n        out.append(sha)", "            continue\n        out.append(sha)"),
"X2 hit inputs not used": ("                    key_inputs = hit_inputs\n", "                    pass\n"),
"X3 cache-keys only ref": ('shas = baseline_candidates(repo, ref_sha) if sys.argv[1] == "--cache-keys" else [ref_sha]', 'shas = [ref_sha]'),
"X4 limit+1": ('f"--max-count={limit}"', 'f"--max-count={limit+1}"'),
"X5 resolve returns at's key of ref": ('            return sha, at, key, payloads, ""', '            return sha, inputs, key, payloads, ""'),
"X6 diff against parent not ref": ('git("diff", "--no-renames", "--name-only", sha, ref_sha)', 'git("diff", "--no-renames", "--name-only", sha + "^1", sha)'),
"X7 closures at ref not sha": ('reaches(files, _closures_at(repo, sha))', 'reaches(files, _closures_at(repo, ref_sha))'),
"X8 capture_reaches base None": ('plan = closure.select(files, base)', 'plan = closure.select(files, None)'),
}
for name,(a,b) in M.items():
    assert src.count(a)==1, (name, src.count(a))
    open(F,"w").write(src.replace(a,b))
    r=subprocess.run([sys.executable,B],capture_output=True,text=True,env={**__import__("os").environ,"PYTHONPATH":"tests/hastub"})
    fails=[l for l in (r.stdout+r.stderr).splitlines() if l.startswith("FAIL") or "Error" in l]
    print(f"{name}: {'KILLED' if r.returncode else 'SURVIVED'} rc={r.returncode}"); [print("   ",l[:160]) for l in fails[:3]]
shutil.copy(O,F)
