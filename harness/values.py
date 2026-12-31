"""values.py PROGRAM SCRIPT REC OUT K LINE=NAME...: repr of NAME just before the statement at LINE, in the whole run (K=0) or in lane K of 4"""
import importlib.util,json,os,sys
prog,scr,rec,out,k=sys.argv[1:6]; P={int(a.split("=")[0]):a.split("=")[1] for a in sys.argv[6:]}
sp=importlib.util.spec_from_file_location("blocks",prog); b=importlib.util.module_from_spec(sp); sp.loader.exec_module(b)
s=b.Script(scr); at={i:P[n.lineno] for i,n in enumerate(s.nodes) if n.lineno in P}; r=b.Runner(s); V={}
order=sorted(b.Links(s,json.load(open(rec))).lanes(4)[int(k)-1][0]) if int(k) else list(range(len(s.nodes)))
order=[i for i in order if i<=max(at)]
def before(i):
    if i in at:
        v=r.g.get(at[i]); V[at[i]]=[repr(x)[:600] for x in v] if isinstance(v,(list,tuple)) else repr(v)[:4000]; json.dump(V,open(out,"w"),indent=1)
r.run(order,before); os._exit(0)
