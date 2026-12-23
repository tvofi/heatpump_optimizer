import sys, collections; sys.path.insert(0,sys.argv[1]+"/tools/audit")
import operation_runner as o
p=o.Package(sys.argv[1]); R="heatpump_optimizer."
print("async_cycle calls:")
import ast
st=p.stale_stopped()
for fn,c in o._restore_calls(p,"async_cycle"): print("  ",fn,"stale-stopped" if fn in st else "runs-on-stale", ast.unparse(c))
guards={fn for fn in p.edges if any(p.skipped(fn,n) for _c,n in p.edges[fn])}
cyc=p.ancestors(guards); roots={f for f in cyc if not p.callers[f]}
for f in sorted(cyc):
    if f not in p.reach(roots): roots.add(f)
for tgt in [(R+"pump_arbiter","switch_supply"),(R+"supply_hold",next(q for (m,q) in p.nodes if m==R+"supply_hold" and any(f==(m,q) for f,_ in o._restore_calls(p,"async_cycle"))))]:
    prev={r:None for r in roots}; q=collections.deque(sorted(roots))
    while q:
        f=q.popleft()
        for c,n in p.edges[f]:
            if c not in prev and not p.dead(f,n) and not p.skipped(f,n): prev[c]=(f,n.lineno); q.append(c)
    print("stale path to",tgt); 
    if tgt not in prev: print("   none"); continue
    x=tgt
    while prev[x]: print("   ",x,"<-",prev[x]); x=prev[x][0]
