import sys,subprocess,os,pathlib
wt=pathlib.Path(os.environ['WT']); f=wt/'dev/audit/harnesses/features_freeze.py'
orig=f.read_text()
M={
 'M1 condition deleted':('    if seam_sources:\n        plants_tree','    if False:\n        plants_tree'),
 'M2 dump->name':('any(ast.dump(n) in texts.get(b, ()) for b in _binds(n))','any(b in texts for b in _binds(n))'),
 'M3 fixpoint never drops':('    while changed:  #','    while False:  #'),
 'M4 non-import resolves':('        if not is_import(binding):\n            return id(binding) in same','        if not is_import(binding):\n            return True'),
 'M5 plants-import arm':(' or (origin == (plants_module, 0, name) and name in plants_names)',''),
 'M6 reference-import arm':('return origin in origins.get(name, ()) or','return False or'),
 'M7 tree_refusals no plants':('plants_source=plants.read_text() if plants.exists() else ""','plants_source=""'),
 'M8 drop frozen tree':('reference = [frozen_tree, plants_tree]','reference = [plants_tree]'),
 'M9 global reads empty':('    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)} - local','    return set()'),
 'M10 binds no Assign':('    if isinstance(node, (ast.Assign, ast.AnnAssign)):\n        targets','    if False:\n        targets'),
}
sel=sys.argv[1:] or list(M)
for k in sel:
    a,b=M[k]; assert orig.count(a)==1,(k,orig.count(a))
    f.write_text(orig.replace(a,b))
    try:
        r=subprocess.run(['python3','tests/zz_ffz_cut.py'],cwd=wt,env={**os.environ,'PYTHONPATH':'tests/hastub'},capture_output=True,text=True,timeout=900)
        fails=[l[:110] for l in r.stdout.splitlines() if 'FAIL' in l]
        print(f"MUTANT {k}: rc={r.returncode} fails={len(fails)}",flush=True)
        for l in fails: print("   ",l,flush=True)
        if r.returncode and not fails: print("   stderr:",r.stderr[-400:],flush=True)
    finally:
        f.write_text(orig)
