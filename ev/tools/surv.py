"""Each surviving mutant on a private copy of the tree: does the WHOLE of tests/structure.py notice?"""
import sys, subprocess, shutil, pathlib, re, importlib.util, os
from concurrent.futures import ThreadPoolExecutor
S=pathlib.Path(sys.argv[1]); names=sys.argv[2].split(",")
src=(S/"tools/mut.py").read_text(); body=src[src.index("M=["):src.index("def load")]; ns={}; exec(body,ns)
def go(n):
    t=next(x for x in ns["M"] if x[0].split()[0]==n) if n!="null" else ("null","","")
    d=S/f"surv-{n}"; shutil.rmtree(d,ignore_errors=True)
    subprocess.run(["git","-C",str(S/"head"),"worktree","add","-q","--detach",str(d),"HEAD"],check=True)
    f=d/"tests/structure.py"; s=f.read_text()
    if n!="null": assert t[1] in s; f.write_text(s.replace(t[1],t[2],1))
    r=subprocess.run(["python3","tests/structure.py"],cwd=d,capture_output=True,text=True)
    o=r.stdout+r.stderr; m=dict(re.findall(r"^RESULT (\w+)=(\S+)",o,re.M))
    subprocess.run(["git","-C",str(S/"head"),"worktree","remove","--force",str(d)])
    return n,t[0],r.returncode,{k:m.get(k) for k in("dead_methods","dead_top_level_symbols","dead_nested_functions","dead_class_constants","name_kept_members","coordinator_private_reach","duplication_copies","const_modules_over_50")},[l.strip()[:110] for l in o.splitlines() if re.search(r"FAIL|GREW|over budget",l)][:3]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(go,names): print(*r,sep=" | ",flush=True)
