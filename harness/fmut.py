"""The delta's own mutants (mut.py's list) against the write door's part of tests/features_actuation.py to its end: one prelude, a fork
for each mutant, the mutated module's code objects put in place of the loaded ones. usage: fmut.py <first line>  (cwd = tree)"""
import os, sys, types, pathlib, re, time
start=int(sys.argv[1]); f=pathlib.Path("tests/features_actuation.py").resolve(); sys.argv=[str(f)]; sys.path.insert(0,str(f.parent))
me=pathlib.Path(__file__).resolve(); text=f.read_text().splitlines(True); g={"__name__":"__main__","__file__":str(f)}
ns={}; exec(re.search(r"^M=\[.*?\)\]$",me.with_name("mut.py").read_text(),re.S|re.M).group(0),ns)
t=time.time(); exec(compile("".join(text[:start-1]),str(f),"exec",dont_inherit=True),g); print("prelude",round(time.time()-t),"s",flush=True)
rest=compile("\n"*(start-1)+"".join(text[start-1:]),str(f),"exec",dont_inherit=True)
def codes(c):
    for k in c.co_consts:
        if isinstance(k,types.CodeType): yield k.co_qualname,k; yield from codes(k)
def swap(mod,src):
    old=dict(codes(compile(pathlib.Path(mod.__file__).read_text(),mod.__file__,"exec",dont_inherit=True)))
    new=dict(codes(compile(src,mod.__file__,"exec",dont_inherit=True))); ch={q for q in new if q in old and (old[q].co_code,repr([c for c in old[q].co_consts if not isinstance(c,types.CodeType)]),old[q].co_names)!=(new[q].co_code,repr([c for c in new[q].co_consts if not isinstance(c,types.CodeType)]),new[q].co_names)}; done=[]
    def go(o):
        for v in list(vars(o).values()):
            v=v.fget if isinstance(v,property) else getattr(v,"__func__",v)
            if isinstance(v,types.FunctionType) and v.__module__==mod.__name__ and v.__qualname__ in ch: v.__code__=new[v.__qualname__]; done.append(v.__qualname__)
            elif isinstance(v,type) and v.__module__==mod.__name__ and v is not o: go(v)
    go(mod); return done
for name,file,a,b in ns["M"]:
    r,w=os.pipe(); pid=os.fork()
    if not pid:
        os.dup2(w,1); os.dup2(w,2); n=[]
        if file:
            mod=sys.modules["heatpump_optimizer."+file[:-3]]; s=pathlib.Path(mod.__file__).read_text()
            if s.count(a)!=1: print("RAISED not applied",s.count(a),flush=True); os._exit(0)
            n=swap(mod,s.replace(a,b))
        print("SWAPPED",n,flush=True); rc=0
        try: exec(rest,g)
        except SystemExit as e: rc=e.code or 0
        except BaseException as e: print("RAISED",repr(e)[:200]); rc=3
        print("RC",rc,flush=True); os._exit(0)
    os.close(w); out=os.fdopen(r,errors="replace").read().splitlines(); os.waitpid(pid,0)
    fails=[l.strip()[:170] for l in out if l.strip().startswith(("FAIL","RAISED"))]; sw=[l for l in out if l.startswith("SWAPPED")]
    print(f"{name:22} {'KILLED' if fails else 'SURVIVED'} {sw} fails {len(fails)} {fails[:1]} {out[-1:]}",flush=True)
