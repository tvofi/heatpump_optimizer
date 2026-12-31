"""Reviewer's harness, item 2: the publish step of ha-typing-bump.yml with main moved at each moment.
usage: python3 pinned.py <checkout>. Loads the fixture out of tests/entities.py, not a copy of it."""
import ast, os, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve(); os.chdir(root); sys.path[:0] = [str(root/"tests"), str(root/"tests/hastub")]
text = (root/"tests/entities.py").read_text()
want = {"_GHA_RUN","_htb","_HTB_WF_PATH","_HTB_WF_TEXT","_HTB_WF_DOC","_HTB_REPO","_HTB_RUN","_HTB_REAL","_HTB_STUB_TOOL",
        "_HTB_STUB_MINT","_HTB_STUB_CURL","_htb_git","_htb_commit","_htb_publish","_htb_spec","_HTB_BOT"}
ns = {"__file__": str(root/"tests/entities.py"), "__name__": "x"}
exec("import os,sys,re,json,subprocess,pathlib,importlib.util\nfrom pathlib import Path\nimport tempfile as _tempfile, yaml as _yaml\nfrom throwaway_git import *\nfrom throwaway_git import throwaway_git_clone, throwaway_git_env, throwaway_git_environ, throwaway_git_init", ns)
body = ast.parse(text).body
def names(n):
    if isinstance(n,(ast.FunctionDef,)): return {n.name}
    if isinstance(n,ast.Assign): return {t.id for t in n.targets if isinstance(t,ast.Name)}
    return set()
picked = [n for n in body if names(n)&want]
for n in body:  # the loader lines above _htb
    seg=ast.unparse(n) if n.lineno in range(54200,54420) else ""
    if "_htb" in seg and "R.check" not in seg and n not in picked and isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign,ast.Expr)): picked.append(n)
picked.sort(key=lambda n:n.lineno)
allnames = {x: n for n in body for x in names(n)}
def load(n, seen=()):
    while True:
        try: return exec(compile(ast.Module([n],[]),"entities","exec"), ns)
        except NameError as e:
            if e.name not in allnames or e.name in seen: raise
            load(allnames[e.name], (*seen, e.name))
for n in picked: load(n)
src = ast.get_source_segment(text, next(n for n in body if isinstance(n,ast.FunctionDef) and n.name=="_htb_publish"))
def variant(*subs):
    s = src
    for a,b in subs:
        assert s.count(a)==1,(a,s.count(a)); s = s.replace(a,b)
    d = dict(ns); exec(s,d); return d["_htb_publish"]
steps = ns["_HTB_WF_DOC"]["jobs"]["publish"]["steps"]
source = next(s for s in steps if s.get("id")=="source")["run"]
# the pin comes from the workflow's own source step, run in the job's checkout
own_pin = ('pinned = _htb_git(work, "rev-parse", "HEAD").strip()  # the source step\'s output',
  'pinned = _source(work, tmp)')
def _source(work,tmp,pre=""):
    o=tmp/"gh_out"; o.write_text("")
    p=subprocess.run(ns["_GHA_RUN"]+[pre+source],cwd=work,env={**os.environ,"GITHUB_OUTPUT":str(o)},capture_output=True,text=True)
    out=dict(l.split("=",1) for l in o.read_text().splitlines()); PIN.append((p.returncode,out.get("sha"),ns["_htb_git"](work,"rev-parse","HEAD").strip())); return out.get("sha","")
ns["_source"]=_source; PIN=[]
# the tool's stub answers 0 for every bundle: here the real one decides
real = ns["_HTB_STUB_TOOL"].replace('if cmd == "verify-bundle":',
 'if cmd == "verify-bundle":\n    import subprocess\n    rc = subprocess.run([sys.executable, "-I", os.environ["REAL"], *sys.argv[1:]]).returncode\n    log=open(os.environ["LOG"],"a"); log.write("bundle-rc %d\\n" % rc); log.close()\n    if rc == 4: sys.exit(4)\nif cmd == "verify-bundle":')
assert real!=ns["_HTB_STUB_TOOL"]; ns["_HTB_STUB_TOOL"]=real
clone='throwaway_git_clone(origin, work, "-q")'
ns["BUDGET"]=(root/"tests/typing_budgets.json").read_text(); ns["RC"]=RC=[]
commit='_htb_commit(src, "tests/requirements-typing.txt", "old\\n")'
budget=(commit,'_htb_commit(src, "tests/typing_budgets.json", BUDGET); '+commit)
rclog=('lines = log.read_text(encoding="utf-8").splitlines()','lines = log.read_text(encoding="utf-8").splitlines(); RC[:] = [l for l in lines if l.startswith("bundle-rc")]; lines = [l for l in lines if l not in RC]')
_v=variant
def variant(*subs): return _v(budget,rclog,*subs)
def mv(f,t): return f'_htb_commit(src, "{f}", "{t}\\n"); _htb_git(src, "push", "-q", str(origin), "main")'
before=(clone, mv("tests/requirements-typing.txt","moved first")+"; "+clone)
other_before=(clone, mv("other.txt","x")+"; "+clone)
evil=(clone, '_htb_git(src,"checkout","-q","-b","evil"); _htb_commit(src,"tests/requirements-typing.txt","evil\\n"); _htb_git(src,"push","-q",str(origin),"evil"); _htb_git(src,"tag","main"); _htb_git(src,"push","-q",str(origin),"refs/tags/main"); _htb_git(src,"checkout","-q","refs/heads/main"); _htb_git(src,"tag","-d","main"); '+clone)
rows={
 "null: main stands still":(variant(own_pin),{}),
 "lock moved before the checkout":(variant(own_pin,before),{}),
 "lock moved after the checkout":(variant(own_pin),{"move_main":True}),
 "lock moved before and after":(variant(own_pin,before),{"move_main":True}),
 "other file moved before the checkout":(variant(own_pin,other_before),{}),
 "a branch 'evil' and a tag 'main' at origin":(variant(own_pin,evil),{}),
 "source step gives nothing (PINNED empty), lock moved before":(variant((own_pin[0],'pinned = ""'),before),{}),
 "source step gives nothing, main still":(variant((own_pin[0],'pinned = ""')),{}),
 "null: PINNED is the pull request's branch":(variant((own_pin[0],'pinned = open_head')),{"open_pr":True}),
}
for k,(f,kw) in rows.items():
    PIN.clear(); RC.clear(); red,pushed,landed,_,out=f(**kw)
    note=next((l for l in out.splitlines() if "skip-base-moved" in l or "::error" in l),"")
    print(f"{k}: red={red} pushed={pushed} landed={landed} pin==HEAD:{[p[0]==0 and p[1]==p[2] for p in PIN]} first arm {RC} | {note}")
# the source step where HEAD does not resolve
import tempfile
with tempfile.TemporaryDirectory() as t:
    t=Path(t); ns["throwaway_git_init"](t/"e","-q","-b","main"); o=t/"o"; o.write_text("")
    p=subprocess.run(ns["_GHA_RUN"]+[source],cwd=t/"e",env={**os.environ,"GITHUB_OUTPUT":str(o)},capture_output=True,text=True)
    print("source step without a HEAD: rc",p.returncode,"output",repr(o.read_text()))
d=ns["_HTB_WF_DOC"]; print("triggers", list(d.get("on",d.get(True))), "| publish checkout", steps[0]["with"], "| steps before source", [s.get("uses","run").split("@")[0] for s in steps[:steps.index(next(s for s in steps if s.get('id')=='source'))]])
