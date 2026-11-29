import subprocess, sys, os, re
wt = os.path.expanduser("~/wt"); f = os.path.join(wt, "dev/audit/harnesses/features_freeze.py")
orig = open(f).read()
M = {
 "M1 condition deleted": ("    if seam_sources:\n        plants_tree", "    if False:\n        plants_tree"),
 "M2 dump->name match": ("any(ast.dump(n) in texts.get(b, ()) for b in _binds(n))", "any(b in texts for b in _binds(n))"),
 "M3 fixpoint never drops": ("                del same[key]\n                changed = True", "                pass"),
 "M4 non-import always resolves": ("            return id(binding) in same", "            return True"),
 "M5 plants-import arm removed": (" or (origin == (plants_module, 0, name) and name in plants_names)", ""),
 "M6 reference-import arm removed": ("return origin in origins.get(name, ()) or ", "return "),
 "M7 tree_refusals no plants": ('plants_source=plants.read_text() if plants.exists() else ""', 'plants_source=""'),
 "M8 reference drops frozen": ("reference = [frozen_tree, plants_tree]", "reference = [plants_tree]"),
 "R1 global_reads keeps params/locals": ("isinstance(n.ctx, ast.Load)} - local", "isinstance(n.ctx, ast.Load)}"),
 "R2 import origin ignores module": ("return (node.module, node.level, a.name)", "return (a.name,)"),
}
for name, (a, b) in M.items():
    assert orig.count(a) == 1, name
    open(f, "w").write(orig.replace(a, b))
    try:
        p = subprocess.run([sys.executable, "tests/_rv_ffz.py"], cwd=wt, capture_output=True, text=True, timeout=400,
                           env={**os.environ, "PYTHONPATH": "tests/hastub"})
        fails = [l.strip()[:70] for l in p.stdout.splitlines() if l.strip().startswith("FAIL")]
        print(f"{name}: rc={p.returncode} fails={len(fails)} {fails} {p.stderr[-200:] if p.returncode and not fails else ''}", flush=True)
    finally:
        open(f, "w").write(orig)
print("restored", subprocess.run(["git", "diff", "--stat", "--", f], cwd=wt, capture_output=True, text=True).stdout or "clean")
