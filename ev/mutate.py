"""Reviewer's mutants for #4866. usage: mutate.py <m1|m2|m3|m4> <worktree>"""
import json,sys,pathlib
m,w=sys.argv[1],pathlib.Path(sys.argv[2]); G=[".claude/workflows/audit-fix.js",".claude/workflows/audit-wave.js"]
def sub(p,a,b,n=1):
    s=(w/p).read_text(); assert s.count(a)>=1,(p,a); (w/p).write_text(s.replace(a,b,n) if n else s.replace(a,b))
FIND='   ".claude/workflows/audit-find.js",\n'
if m in("m1","m2"): sub("tests/closures.json",FIND,FIND+"".join(f'   "{g}",\n' for g in G))
if m=="m2": sub("tests/closure.py",'    ".claude/workflows/audit-find.js",\n','    ".claude/workflows/audit-find.js",\n'+"".join(f'    "{g}",\n' for g in G))
if m=="m3":  # un-reindexed: base indices over the head's 615 paths
    import subprocess
    t=json.loads(subprocess.check_output(["git","-C",str(w),"show",sys.argv[3]+":tests/case_closures.json"])); t["files"]=[f for f in t["files"] if f not in G]
    (w/"tests/case_closures.json").write_text(json.dumps(t))
if m=="m4": sub("tools/ci/selftest_closures.json",'    ".claude/workflows/audit-find.js",\n','    ".claude/workflows/audit-find.js",\n'+"".join(f'    "{g}",\n' for g in G),0)
