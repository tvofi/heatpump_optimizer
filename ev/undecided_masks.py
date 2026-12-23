"""Does the undecided bare-name join hide seams at the head? Drop undecided joins one bare name at a time
and print the seams that APPEAR. If 'can only over-report' holds, none ever appears. Reviewer-built."""
import sys,ast
sys.path.insert(0,sys.argv[1]); import n_stale_step_actuation as M
T=M.Tree; root=sys.argv[2]; tree=T(root)
M.Tree=lambda r:tree
key=lambda rows:{(f.split("heatpump_optimizer/")[-1],n) for f,l,n,s in rows}
full=key(M.scan(root)); orig=tree.targets
cache={}
def tg(c,r):
    if id(c) not in cache: cache[id(c)]=orig(c,r)
    return cache[id(c)]
tree.targets=tg; M.scan(root)
names=set()
for r in tree.recs:
    for s in ast.walk(r["node"]):
        if isinstance(s,ast.Call) and M._name(s.func) in tree.by_name and tg(s,r) is None: names.add(M._name(s.func))
print("full",len(full),"undecided names",len(names))
def run(drop):
    tree.targets=lambda c,r:[] if tg(c,r) is None and M._name(c.func) in drop else tg(c,r)
    return key(M.scan(root))
a=run(names); print("all undecided dropped:",len(a)); print(" appear:",sorted(a-full)); print(" vanish:",sorted(full-a))
import time; t0=time.time(); d=time.time()-t0
reachnames=[n for n in sorted(names)]
hit={}
for n in reachnames:
    if time.time()-t0>45: print("stopped at",n); break
    g=run({n})-full
    if g: hit[n]=sorted(g)
for n,g in hit.items(): print("dropping",n,"reveals",g)
