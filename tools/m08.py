"""m08.py <out.jsonl> <rows> <arms> <jitters>: the a1 rows and arms, own solves, with the tank path, the window floor and the misses kept.
Run from a tree root: OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:. python3 m08.py ..."""
import sys, os, json, time
sys.path.insert(0, os.environ["A1"]); import bench5 as B
import numpy as np, multiprocessing as mp
for b in ("winter_single_dhw","winter_two_zone_dhw","shoulder_two_zone","extreme_prices"):   # the judge's own derates
    for d in (0.15,0.45): B.var(f"{b}+part3_{d}",b,param_overrides={"cop_partload_derate":d}); B.var(f"{b}+part3_{d}legs",b,param_overrides={"cop_partload_derate":d},opt_overrides=B.LEGS)
O=B.O; D=B.D
def solve(t):
    n,a,j=t; keep={}
    oo=O.HeatPumpOptimizer.optimize
    def cap(self,*x,**k):
        keep["k"]=k; keep["x"]=x; keep["r"]=oo(self,*x,**k); keep["o"]=self; return keep["r"]
    O.HeatPumpOptimizer.optimize=cap
    try: row=B.solve((n,a,j))
    finally: O.HeatPumpOptimizer.optimize=oo
    r=keep.get("r")
    if r is None: return dict(row=n,arm=a,j=j,err=str(row))
    f=lambda v: [round(float(x),4) for x in np.asarray(v,float)]
    sc={k:(f(v) if np.ndim(v)==1 and len(v)>20 and np.asarray(v).dtype.kind in "fiub" else None) for k,v in vars(r).items() if v is not None and np.ndim(v)==1}
    return dict(row=n,arm=a,j=j,bench=row[3:],series={k:v for k,v in sc.items() if v and k in("dhw_temp_trajectory","dhw_power_schedule","power_schedule")},req=f(keep["o"]._dhw_requirement) if keep["o"]._dhw_requirement is not None else None)
if __name__=="__main__":
    out,rows,arms,J=sys.argv[1:5]
    rows=[n for n in B.S if "part3" in n] if rows=="derate" else [n for n in B.S if any(a in B.serving(n) for a in arms.split(","))] if rows=="serving" else rows.split(",")
    ts=[(n,a,j) for j in range(int(J)) for n in rows for a in arms.split(",")]
    with mp.get_context("fork").Pool(4,maxtasksperchild=8) as p, open(out,"w") as fh:
        for x in p.imap(solve,ts): fh.write(json.dumps(x)+"\n"); fh.flush()
    print("DONE",len(ts))
