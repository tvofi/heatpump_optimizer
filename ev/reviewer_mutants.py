"""Reviewer's own targeted mutants of tests/structure.py's unsettled-row code, judged by unsettled_row_self_check()."""
import concurrent.futures as cf, pathlib, shutil, subprocess, sys, tempfile
W=pathlib.Path("/root/wt"); TXT=(W/"tests/structure.py").read_text()
M=[("null (unmutated)",None,None),
("caps not applied","    budget_keys.update(unsettled.caps)\n","    pass\n"),
("min->max","        return min(values), None","        return max(values), None"),
("always PR-local","        if landed and _git_out(","        if False and _git_out("),
("ancestor off",'_git_out("merge-base", "--is-ancestor", landed, base) is not None','True'),
("ref order",'for ref in ("origin/main", "main")\n                     if','for ref in ("main", "origin/main")\n                     if'),
("breached const",None,None),
("landing no first-parent",'"rev-list", "--first-parent", upstream','"rev-list", upstream'),
("record uses numbers","{**previous, **unsettled_caps(previous).caps}","previous"),
("cap only tightens","            found.caps[key] = cap\n","            found.caps[key] = min(cap, budgets[key])\n"),
("cap only loosens","            found.caps[key] = cap\n","            found.caps[key] = max(cap, budgets[key])\n"),
("measure at upstream tip","revs, where = [base],","revs, where = [upstream],"),
("landing searched at base","landing_commit(key, upstream)","landing_commit(key, base)"),
("no cache_clear","        _flow_static.cache_clear()\n        REPO_ROOT, PACKAGE_DIR","        REPO_ROOT, PACKAGE_DIR"),
("SEAM_MAP not switched",'            SEAM_MAP_FILE = tmp_path / "tests" / "seam_map.json"\n            result = measure()','            result = measure()'),
("REPO_ROOT not switched",'            REPO_ROOT = tmp_path\n            PACKAGE_DIR = pkg\n','            PACKAGE_DIR = pkg\n'),
]
i=TXT.index("def ratchet(result"); j=TXT.index("breached=",i); k=TXT.index("\n",j); print("breached line:",TXT[j:k])
def run(m):
    n,o,w=m; t=TXT
    if n=="breached const": t=TXT[:j]+"breached=False)"+TXT[k:]
    elif o is not None:
        if t.count(o)!=1: return n,f"BAD-ANCHOR {t.count(o)}",""
        t=t.replace(o,w)
    with tempfile.TemporaryDirectory() as td:
        r=pathlib.Path(td); (r/"tests").mkdir()
        for f in (W/"tests").iterdir():
            if f.name!="structure.py": (r/"tests"/f.name).symlink_to(f)
        (r/"tests/structure.py").write_text(t)
        for d in ("tools","custom_components"): (r/d).symlink_to(W/d)
        c="import sys;sys.path.insert(0,%r);import structure as s;c=s.unsettled_row_self_check();b=[m for m,o in c if not o];print(len(c),'checks',len(b),'failed;',' | '.join(b)[:200]);sys.exit(bool(b))"%str(r/"tests")
        p=subprocess.run([sys.executable,"-B","-c",c],capture_output=True,text=True,timeout=150)
        return n,("SURVIVED" if p.returncode==0 else "killed"),(p.stdout.strip() or p.stderr.strip().splitlines()[-1])
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(run,M): print("%-26s %-10s %s"%r,flush=True)
