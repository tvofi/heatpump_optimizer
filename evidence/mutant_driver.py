import sys, subprocess, shutil, os, pathlib
muts = {
 "clause-c": ('if n not in paired and not v.whole and not v.order_free]', 'if False]'),
 "clause-d-back": ('elif mate is not None and mate.order_free and _a6_partner(mate) != name:', 'elif False:'),
 "multiplicity": ('copies = sum(n for r, n in extra.items() if r in kept)', 'copies = 0'),
 "repair-allowance": ('max(0, fresh - 1)', 'fresh'),
 "multiset-exclusion": ('if k != tuple(path) and not any(k[:len(p)] == p for p in lists)', 'if k != tuple(path)'),
 "zipped-tuple": ('return (tuple(path[:-1]),) + ((tuple(path[:-2]) + (partner,),) if partner else ())', 'return (tuple(path[:-1]),)'),
 "own-cell-not-excluded": ('enumerate(_a6_rows(seed, lists)) if i != cell)', 'enumerate(_a6_rows(seed, lists)))'),
 "paired-own-only": ('paired = {partner} | {_a6_partner(v) for v in siblings.values() if v.order_free}', 'paired = {partner}'),
 "clause-a-weak": ('if parts.count("#") != 1 or parts[-1] != "#" or len(parts) < 2:', 'if parts[-1] != "#":'),
}
name = sys.argv[1]; old, new = muts[name]
d = pathlib.Path(f"/root/mut-{name}"); shutil.rmtree(d, ignore_errors=True)
subprocess.run(f"git -C /root/wt-head archive HEAD | (mkdir -p {d} && tar -x -C {d})", shell=True, check=True)
f = d/"tests/finite_boundary.py"; s = f.read_text(); assert s.count(old)==1, name; f.write_text(s.replace(old,new))
r = subprocess.run("python3 tests/finite_boundary.py", shell=True, cwd=d, env={**os.environ,"PYTHONPATH":"tests/hastub"}, capture_output=True, text=True, timeout=900)
fails=[l for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l or "Error" in l][:3]
print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {fails}")
shutil.rmtree(d)
