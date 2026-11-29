import sys, subprocess, hashlib, pathlib
root = sys.argv[1]; f = pathlib.Path(root, "tests/env_drift.py"); orig = f.read_text()
h0 = hashlib.sha256(orig.encode()).hexdigest()
M = {
 "M11 main() bypasses cache_lookup": ("key_inputs, key, entry_path, cached_baseline, why_not = cache_lookup(\n                    repo, directory, ref_sha, everything)",
   "key_inputs = cache_key_inputs(repo, ref_sha, everything)\n                key = cache_key(key_inputs)\n                entry_path = cache_entry_path(directory, key)\n                cached_baseline, why_not = cache_load(entry_path, key)"),
 "M15 drop files-and guard": ("files and reaches(files, _closures_at(repo, sha))", "reaches(files, _closures_at(repo, sha))"),
 "M6 break->continue": ("_closures_at(repo, sha)):\n            break", "_closures_at(repo, sha)):\n            continue"),
 "M7 lookup candidates->[ref]": ("key_inputs, baseline_candidates(repo, ref_sha))", "key_inputs, [ref_sha])"),
 "M8 --cache-keys shas->[ref]": ("shas = baseline_candidates(repo, ref_sha) if", "shas = [ref_sha] if"),
 "M9 hit keeps ref inputs": ("        key_inputs = hit_inputs\n", "        pass\n"),
 "M10 select drops base": ("closure.select(files, base)", "closure.select(files)"),
 "M12 closure guard removed": ("    if (here or {}).get(DRIFT_SELF) != (there or {}).get(DRIFT_SELF):\n        return out", "    if False:\n        return out"),
 "M13 limit ignored": ('f"--max-count={limit}", ref_sha', '"--max-count=100", ref_sha'),
 "M16 resolve hit returns ref inputs": ("return sha, at, key, payloads, \"\"", "return sha, inputs, key, payloads, \"\""),
 "R1 resolve returns first-candidate key on hit": ("            return sha, at, key, payloads, \"\"", "            return sha, at, cache_key(inputs), payloads, \"\""),
 "R2 append before break check": ("            break\n        out.append(sha)", "            out.append(sha); break\n        out.append(sha)"),
 "R3 lookup entry path of ref key": ("    return key_inputs, key, cache_entry_path(directory, key), payloads, why_not", "    return key_inputs, key, cache_entry_path(directory, cache_key(cache_key_inputs(repo, ref_sha, everything))), payloads, why_not"),
 "R4 cache-keys prints ref key each line": ("            print(cache_key({**inputs, **_baseline_identity(repo, sha)}))", "            print(cache_key(inputs))"),
 "R5 capture_reaches always False": ('    return plan["mode"] != "scoped" or DRIFT_SELF in plan["run"]', "    return False"),
}
try:
  for name, (a, b) in M.items():
    n = orig.count(a)
    if n != 1: print(f"{name}: ANCHOR count={n} SKIP"); continue
    f.write_text(orig.replace(a, b))
    r = subprocess.run([sys.executable, "/tmp/drv/run_block.py", root], capture_output=True, text=True)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    res = [l for l in r.stdout.splitlines() if l.startswith("RESULT")]
    print(f"{name}: {'KILLED' if r.returncode else 'SURVIVED'} rc={r.returncode} {res} {r.stderr.strip().splitlines()[-1:] if r.returncode and not fails else ''}")
    for l in fails: print("   ", l[:200])
finally:
  f.write_text(orig)
  print("restored", hashlib.sha256(f.read_text().encode()).hexdigest() == h0)
