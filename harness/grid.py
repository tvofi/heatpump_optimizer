import sys; from concurrent.futures import ProcessPoolExecutor
import learner_sim as L
E=L.E
def one(a):
    kind,true,lab,kw=a; p=L.house(kind); tr=[]
    try: lr,d,f=L.run(p,true,trace=tr,**kw)
    except Exception as e: return f"{kind:10s} {true:4} {lab:18s} EXC {e!r}"
    s=float(lr.scales[0]); return f"{kind:10s} {true:4} {lab:18s} {s:6.3f} {100*(s/true-1):+7.1f}% n={lr.count:4d} d={lr.zone_counts} {str(lr.reason):15s} dis={d:6.1f}h first={f} days={tr[:4]}"
V=[("ideal",{}),("tank .5K steps",dict(q=.5)),("tank .1K noise",dict(noise=.1)),("no heat meter",dict(meter=False)),("5 min",dict(step=1/12)),
   ("sun 4 kW",dict(solar=4.,out=2.)),("sun4 no meter",dict(solar=4.,out=2.,meter=False)),("no sun, mild",dict(out=2.)),("mild no meter",dict(out=2.,meter=False)),("long store cycle",dict(on=35.,off=60.))]
if __name__=="__main__":
    jobs=[(k,t,l,kw) for k in (E.EMITTER_RADIATORS,E.EMITTER_FLOOR) for t in (.15,.3,1.,2.) for l,kw in V]
    with ProcessPoolExecutor(4) as x:
        for r in x.map(one,jobs): print(r,flush=True)
