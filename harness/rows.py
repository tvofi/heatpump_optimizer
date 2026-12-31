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
# item 4: the suite's own _HTB_PUB rows, over mutants of the fixture's two clones and of the step they serve
rowsrc = ast.get_source_segment(text, next(n for n in body if isinstance(n,ast.Assign) and names(n)=={"_HTB_PUB"}))
RUN=ns["_HTB_RUN"]
def go(label, subs=(), run=None):
    d=dict(ns); d["_HTB_RUN"]=run or RUN; s=src
    for a,b in subs:
        assert s.count(a)==1,a; s=s.replace(a,b)
    try:
        exec(s,d); exec(rowsrc,d)
        print(label,"->",{k:g[:3] for k,(g,w) in d["_HTB_PUB"].items() if g[:3]!=w} or "all rows as wanted")
    except Exception as e: print(label,"-> raises",type(e).__name__,str(e)[-160:].replace(str(root),"."))
def cut(a,b=""):
    assert RUN.count(a)==1,(a,RUN.count(a)); return RUN.replace(a,b)
go("null")
go("fixture: the origin is not bare",[('throwaway_git_clone(src, origin, "-q", "--bare")','throwaway_git_clone(src, origin, "-q")')])
go("fixture: the work tree is a clone of src, not of origin",[('throwaway_git_clone(origin, work, "-q")','throwaway_git_clone(src, work, "-q")')])
go("step: a refused push is passed over (needs the bare origin's hook)",run=cut('|| die "push refused"','|| :'))
go("step: main is not fetched again (needs the clone's origin)",run=cut('"${AUTHOR_GIT[@]}" fetch -q origin main || die "main not fetched"',':'))
go("step: the second lock compare is gone",run=cut('if [ "$now_sha" != "$BASE_LOCK_SHA256" ]; then','if false; then'))
go("step: the old lock is read from a ref that is not there",run=cut('git show "$PINNED":','git show "nope$PINNED":'))
