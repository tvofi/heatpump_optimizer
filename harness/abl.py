"""which part of the rule repeats the stop: 'no step under' = the day's bar in force from the start; 'no hold' = with a stop kept, the value held is dropped too."""
import attack as A, math
AR=A.AR; U=AR.ArbiterState.steps_under; G=AR.ArbiterState.coarse_gap_k
C={"hover +.45":dict(step=.5,start_k=3.,stop_k=1.,hyst=True,load=6.,pmin=.95),"hover +.45 sym":dict(step=.5,start_k=1.,stop_k=1.,hyst=False,load=6.,pmin=.95),
"lag 5":dict(step=1.,start_k=2.,stop_k=.5,hyst=True,load=6.,lag=5.),"lag 5, 2 K":dict(step=2.,start_k=3.,stop_k=1.,hyst=True,load=6.,lag=5.),"lag 2":dict(step=1.,start_k=2.,stop_k=.5,hyst=True,load=6.,lag=2.),"min +.2":dict(step=.5,start_k=1.,stop_k=1.,load=6.,pmin=.7),"min +.3":dict(step=.5,start_k=1.,stop_k=1.,load=6.,pmin=.8),
"zero 6 min":dict(step=1.,load=8.,kw=.53,bias=.5,sensor=1.,hours=12.,dark=range(30,36)),"zero 6 min, load 4":dict(step=1.,load=4.,kw=.53,bias=.5,sensor=1.,hours=12.,dark=range(30,36)),"zero 6 min step .5":dict(step=.5,load=6.,kw=1.,bias=.5,sensor=1.,hours=12.,dark=range(30,36)),"zero 6 min step 1 s.1":dict(step=1.,load=6.,kw=1.,bias=.5,hours=12.,dark=range(30,36))}
for n,c in C.items():
    o=[]
    for arm in("as is","no step under","no hold"):
        AR.ArbiterState.steps_under=(lambda s,now:False) if arm=="no step under" else U
        AR.ArbiterState.coarse_gap_k=(lambda s,h,k:0. if s.low_stop else G(s,h,k)) if arm=="no hold" else G
        r=A.run(**c); o.append((arm,r["starts"],r["kwh"],r["top"],r["by_hour"][-1],r["low_stop"][11:16]))
    print(n,*o,flush=True)
