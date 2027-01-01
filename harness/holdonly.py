"""Hold only against the release and 9e06b7bb. usage: holdonly.py <tree> <plant tree>; 3 h a case; prints starts, kWh, set-point at 0, 30 .. 180 min, highest."""
import sys; from concurrent.futures import ProcessPoolExecutor
import attack as A, ast, math
from pathlib import Path
P=A.P; P.math=math; n=next(n for n in ast.parse((Path(sys.argv[2])/"tests/plants.py").read_text()).body if getattr(n,"name","")=="_sc_loop"); exec(compile(ast.Module([n],[]),"l","exec"),P.__dict__)
R=dict(plan=.5,load=8.,step=1.,sensor=1.,stop_k=5.,start_k=2.,lift=5.,hyst=False,low=.5); X=dict(plan=.5,load=8.,bias=.5,kw=.53,step=1.)
F=dict(start_k=2.,stop_k=.5,hyst=True,load=6.); S=dict(step=.5,start_k=3.,stop_k=1.,hyst=True,load=6.)
C={"reporting house":("sc",R),"reporting house, sensor +0.8 K":("sc",dict(R,bias=.8)),"reporting house, load 4 kW":("sc",dict(R,load=4.)),"reporting house, load 2 kW":("sc",dict(R,load=2.)),"reporting house, one real stop":("sc",dict(R,kill=30)),"reporting house, after hot water":("sc",dict(R,hot=15)),
"climb case (offset 0.5)":("sc",X),"climb case, cold start 33":("sc",dict(X,load=4.,kw=1.5,supply=33.)),"climb case, plan 2 kW":("sc",dict(X,plan=2.,load=12.)),"0 kW read 6 min":("sc",dict(X,dark=tuple(range(30,36)))),"0 kW read 1 min":("sc",dict(X,dark=(30,))),
**{f"#3380 {s} K, hysteresis {'read' if r else 'not read'}":("fb",dict(step=s,read=r)) for s in(.1,.5,1.) for r in(True,False)},
"block: lag 1 min":("at",dict(F,step=1.,lag=1.)),"block: lag 2 min":("at",dict(F,step=1.,lag=2.)),"block: lag 5 min":("at",dict(F,step=1.,lag=5.)),"block: 2 K step, lag 5 min":("at",dict(step=2.,start_k=3.,stop_k=1.,hyst=True,load=6.,lag=5.)),
"block: minimum 0.3 kW over":("at",dict(S,pmin=.8)),"block: minimum 0.45 kW over":("at",dict(S,pmin=.95)),"block: as above, load 3 kW":("at",dict(S,pmin=.95,load=3.))}
ROWS=[]
def f(k):
    w,c=C[k]
    if w=="sc": r=P._sc_loop(hours=3.,**c); st,kwh,path=round(r["starts"]*3),r["kw"]*3,[x[3] for x in r["rows"]]
    elif w=="fb":
        import inspect
        c=dict(c); read=c.pop("read"); I=P._FbCoord.__init__
        def init(s,*a,**y): I(s,*a,**y); object.__setattr__ if 0 else None; s._rd=.5 if read else None
        G=P._FbCoord.arbiter_inputs
        def g(s): s._current_state.space_start_hysteresis_k=.5 if read else None; return G(s)
        P._FbCoord.arbiter_inputs=g; r=P._fb_sim(**c,feedback=True); P._FbCoord.arbiter_inputs=G
        st,kwh,path=r["starts"],sum(x[2] for x in r["trace"])/60,[x[3] for x in r["trace"]]
    else:
        K=[]; o=A.run.__globals__["round"] if "round" in A.run.__globals__ else None
        r=A.run(hours=3.,path=K,**c); st,kwh,path=r["starts"],r["kwh"],K
    return k,(st,round(kwh,2),[path[min(i,len(path)-1)] for i in range(0,181,30)],max(path[3:]))
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for k,v in ex.map(f,C): print(k,*v,sep="|",flush=True)
