"""Three days a case: how a stop is recognised, and the blocks of 9e06b7bb. usage: signs.py <tree> <out.json> [procs] [only]; judge: signs_judge.py"""
import sys,json,itertools,time
import attack3 as A
from concurrent.futures import ProcessPoolExecutor
H=72.; D=dict(load=[(0,5.),(8,3.5),(18,6.),(32,3.5),(42,6.),(56,3.5),(66,5.)],plan=[(0,.5),(6,1.),(9,.5),(30,1.),(33,.5),(54,1.),(57,.5)],hours=H)
SIGN={"plain":{},"meter late 2":dict(lag=2.),"meter late 5":dict(lag=5.),"meter every 5 min":dict(every=5),"meter late 10":dict(lag=10.),"meter every 10 min":dict(every=10),"late 5, +.45":dict(lag=5.,pmin=.95),"meter late 10, .5 kW steps":dict(lag=10.,res=.5),
"lowest draw +.45":dict(pmin=.95),"cycles itself 20/10":dict(cyc=(20,10)),"cycles itself 50/5":dict(cyc=(50,5)),
"defrost, meter on":dict(frost=(70,6,False)),"defrost, meter zero":dict(frost=(70,6,True)),"hot water":dict(dhw=((300,390,False),(1050,1095,False))),"hot water, then off":dict(dhw=((300,390,True),(1050,1095,True))),
"outside stop each day":dict(kill=(200,1640,3080)),"false 0 kW 6 min each day":dict(dark=tuple(d*1440+200+i for d in range(3) for i in range(6))),"restarts":dict(reboot=(90,400,1300,1600,3000)),
"late 5, hot water, restart":dict(lag=5.,dhw=((300,390,True),(1050,1095,True)),reboot=(400,1300,3000)),"offset .5":dict(bias=.5)}
V={}
for (n,x),s,(a,b),h in itertools.product(SIGN.items(),(.5,1.,2.),((2.,.5),(3.,1.),(2.,2.)),(True,False)): V[f"{n}|step {s} start {a} stop {b} {'read' if h else 'unread'}"]=dict(D,step=s,start_k=a,stop_k=b,hyst=h,**x)
R=dict(plan=.5,load=8.,step=1.,sensor=1.,stop_k=5.,start_k=2.,lift=5.,low=.5,hours=H)
for n,x in {"exact":{},"+.5":dict(bias=.5),"+.8":dict(bias=.8),"+.8, load 4":dict(bias=.8,load=4.),"+.8, hot water":dict(bias=.8,dhw=((300,390,False),(1050,1095,False))),"+.8, restarts":dict(bias=.8,reboot=(90,1300)),"+.8, late 5":dict(bias=.8,lag=5.),"+.8, outside stop":dict(bias=.8,kill=(200,))}.items(): V[f"reporting house|{n}"]=dict(R,**x)
def f(k): return k,A.run(**V[k])
if __name__=="__main__":
    from concurrent.futures import as_completed
    import os,random
    out=sys.argv[2]; done={json.loads(l)[0] for l in open(out)} if os.path.exists(out) else set()   # one line a case, so a run can be resumed and read early
    K=[k for k in V if k not in done and (len(sys.argv)<5 or sys.argv[4] in k)]; random.Random(1).shuffle(K); K.sort(key=lambda k:not k.startswith("reporting"))
    with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv)>3 else 6) as ex, open(out,"a") as o:
        for j in as_completed([ex.submit(f,k) for k in K]): o.write(json.dumps(j.result())+"\n"); o.flush()
