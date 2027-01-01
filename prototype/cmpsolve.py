"""cmpsolve.py <case> <tree[:proto]>...: full solves, CPU, peak memory, whether every field but the clock equals the first."""
import sys,subprocess,os,pickle
if sys.argv[1]=="--one":
    _,_,tree,case,proto,outf=sys.argv; sys.argv=["x",tree,"-"]; sys.path.insert(0,__file__.rsplit("/",1)[0]); import solve,golden,time,resource,dataclasses,numpy as np
    from heatpump_optimizer import optimizer as om
    if proto!="-": __import__(proto).install()
    g=[0]; f=om._fused_value_and_gradient
    def hf(*a):
        h=f(*a)
        def one(x,*b): g[0]+=1; return h(x,*b)
        return one
    om._fused_value_and_gradient=hf
    b=solve.build(case); inp=solve.solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=golden.START)
    m=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss; t=time.process_time(); r=b["optimizer"].optimize(inputs=inp); t=time.process_time()-t
    d={k.name:repr(v.tolist() if isinstance(v:=getattr(r,k.name),np.ndarray) else v) for k in dataclasses.fields(r) if k.name not in("solve_time_ms",)}
    pickle.dump((t,g[0],(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss-m)/1024,d),open(outf,"wb")); sys.exit()
case=sys.argv[1]; ref=None
for spec in sys.argv[2:]:
    tree,_,proto=spec.partition(":"); o=f"{os.environ['HOME']}/cs-{case}-{os.path.basename(tree)}-{proto}.pkl"
    subprocess.run([sys.executable,__file__,"--one",tree,case,proto or "-",o],capture_output=True)
    t,g,mem,d=pickle.load(open(o,"rb")); ref=ref or d
    print(f"{case:28s} {os.path.basename(tree):10s} {proto:5s} {5*t:6.1f} Pi s  {1e3*t/max(g,1):6.2f} ms/grad {g} grads  +{mem:.1f} MB  differs: {[k for k in d if d[k]!=ref[k]]}",flush=True)
