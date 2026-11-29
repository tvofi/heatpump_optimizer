import shutil,subprocess,sys,tempfile,os
WT=os.path.expanduser("~/wt")
M={
 "G1 gate runs nothing on a SCOPED plan": ("    return run(script, ids, key=line)\n","    return 0\n"),
 "G2 gate ignores the plan (runs whole)": ("    return run(script, ids, key=line)\n","    return run(script, None, key=line)\n"),
 "G3 gate event read from wrong var": ('event=os.environ.get("HPO_CI_EVENT", "")','event="pull_request"'),
 "S1 function global treated local": ("    return out - glob\n","    return out\n"),
 "S2 comprehension first iter in inner scope": ("        _free_reads(gens[0].iter, local, out)\n","        _free_reads(gens[0].iter, local | {t.id for g in gens for t in ast.walk(g.target) if isinstance(t, ast.Name)}, out)\n"),
 "S3 default args not read": ("        for e in getattr(node, \"decorator_list\", []) + a.defaults + [d for d in a.kw_defaults if d]:\n","        for e in getattr(node, \"decorator_list\", []):\n"),
 "S4 with-target own in body off": ("            for st in top.body:\n                _free_reads(st, tgt, got)\n        else:","            for st in top.body:\n                _free_reads(st, frozenset(), got)\n        else:"),
}
for name,(a,b) in M.items():
    d=tempfile.mkdtemp()
    shutil.copytree(WT+"/tests",d+"/tests",symlinks=True,ignore=shutil.ignore_patterns("__pycache__","golden","mutation_ledger")); shutil.copytree(WT+"/tools/merge",d+"/tools/merge")
    os.makedirs(d+"/custom_components/heatpump_optimizer"); shutil.copy(WT+"/custom_components/heatpump_optimizer/manifest.json",d+"/custom_components/heatpump_optimizer/")
    p=d+"/tests/case_select.py"; s=open(p).read(); n=s.count(a)
    if n!=1: print(name,"UNAPPLIED count",n); continue
    open(p,"w").write(s.replace(a,b))
    r=subprocess.run([sys.executable,"tests/case_select.py","--self-test"],cwd=d,capture_output=True,text=True,env=dict(os.environ,PYTHONPATH="tests/hastub"))
    fails=[l for l in r.stdout.splitlines() if "FAIL" in l]
    print(name, "rc=",r.returncode, "SURVIVED" if r.returncode==0 else "KILLED", fails[:2])
    shutil.rmtree(d)
