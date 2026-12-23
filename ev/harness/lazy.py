"""Reviewer-built: evaluate chosen top-level R.check statements of tests/entities.py, resolving each NameError by running that name's
nearest preceding top-level binding (and in-place mutators between). usage: lazy.py <tree>; rc 1 if a selected check fails, 3 if unmeasurable"""
import ast, sys, os, re, builtins
tree=os.path.abspath(sys.argv[1]); path=tree+"/tests/entities.py"; os.chdir(tree); sys.path[:0]=[tree+"/tests/hastub",tree+"/tests",tree]
LB=["the closures job's limit clears","and losing either guard's exit","CI-1: the existing-ci step's own file","and an existing-ci step that writes another file","the CI umbrella: DESIGN-P2's","closures recording refuses non-Linux","governance.yml's instrument-self-tests skips on selftests==","CI-1: merge-main dispatches only","and a dispatch step that ignores approved.txt"]
src=open(path).read(); body=ast.parse(src).body
def binds(n):
    if isinstance(n,(ast.FunctionDef,ast.ClassDef)): return {n.name}
    if isinstance(n,(ast.Import,ast.ImportFrom)): return {(a.asname or a.name).split('.')[0] for a in n.names}
    s=set(); st=[n]
    while st:
        x=st.pop()
        if isinstance(x,(ast.Lambda,ast.ListComp,ast.SetComp,ast.DictComp,ast.GeneratorExp)): continue
        if isinstance(x,(ast.FunctionDef,ast.ClassDef)): s.add(x.name); continue
        if isinstance(x,(ast.Import,ast.ImportFrom)): s|=binds(x); continue
        if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store): s.add(x.id)
        st+=ast.iter_child_nodes(x)
    return s
B=[binds(n) for n in body]
ischeck=lambda n:isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=="R.check"
class Rec:
    n=bad=0
    def check(s,l,ok,d="",*a,**k): s.n+=1; s.bad+=not ok; print(("ok   " if ok else "FAIL ")+l[:100]+("" if ok else " :: "+str(d)[:600]))
R=Rec(); g={"__name__":"__main__","__file__":path,"R":R}; done=set()
def run(i,depth=0):
    if isinstance(body[i],ast.Try):   # its except would swallow the NameError: bind what it reads first
        for nm in sorted({x.id for x in ast.walk(body[i]) if isinstance(x,ast.Name)}-B[i]):
            pre=[j for j in range(i) if nm in B[j]]
            if nm not in g and pre and pre[-1] not in done: done.add(pre[-1]); run(pre[-1],depth+1)
    code=compile(ast.Module([body[i]],[]),path,"exec")
    for _ in range(400):
        try: exec(code,g); return
        except NameError as e:
            nm=e.name; 
            if nm is None or depth>80: raise
            tb=e.__traceback__
            while tb.tb_next: tb=tb.tb_next
            ln=tb.tb_lineno if tb.tb_frame.f_code.co_filename==path else body[i].lineno
            c=[j for j in range(len(body)) if nm in B[j] and j not in done and j!=i]
            pre=[j for j in c if body[j].lineno<=max(ln,body[i].lineno)]
            if not (pre or c): raise
            j=pre[-1] if pre else c[0]; done.add(j); run(j,depth+1)
            for m in range(j+1,min(j+7,len(body))):   # the statement that fills it (exec_module, append, update, a loop)
                if m!=i and not ischeck(body[m]) and m not in done and not any(x not in g and any(x in B[d] for d in done) for x in {y.id for y in ast.walk(body[m]) if isinstance(y,ast.Name)}) and isinstance(body[m],(ast.Expr,ast.For)) and nm in {x.id for x in ast.walk(body[m]) if isinstance(x,ast.Name)}: done.add(m); run(m,depth+1)
            if nm not in g: raise
    raise RuntimeError("no fixpoint")
try:
    k=0
    for i,n in enumerate(body):
        if not ischeck(n): continue
        lab=ast.unparse(n.value.args[0]); u={x.id for x in ast.walk(n) if isinstance(x,ast.Name)}
        if any(w in lab.replace("\\'","'") for w in LB) or u&{"_MM_DEFECTS","_MM_NULL","_mc_shape"}: k+=1; run(i)
except Exception as e:
    import traceback; traceback.print_exc(limit=-4); sys.exit(3)
print("RESULT selected",k,"checks",R.n,"failed",R.bad); sys.exit(1 if R.bad else 0)
