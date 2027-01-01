import sys,json
import rev_loop as R
from concurrent.futures import ProcessPoolExecutor
PA=R.PA
head='stop_gap' in open(R.PA.__file__).read()
V={}
for sk in (.5,.7,1.,2.,4.):
  for b in (0.,.4,.8):
    for kill in (None,20,33):
      k=dict(step=1.,sensor=1. if sk>=2 else .1,stop_k=sk,start_k=min(sk,2.),loss=.06,cap=.4,bias=b,minutes=180,kill=kill)
      V[f"stop_k={sk} bias={b} extstop={kill}"]=(k,False)
      if head: V[f"stop_k={sk} bias={b} extstop={kill} NOBAR"]=(k,True)
def f(i):
  k,(kw,nobar)=i
  gaps=[]
  if head:
    o=PA._feedback_stopped if not hasattr(PA,'_o') else PA._o
    PA._o=o
    def fs(held,*a):
      r=o(held,*a)
      if held.stop_gap and (not gaps or gaps[-1]!=round(held.stop_gap[0],2)): gaps.append(round(held.stop_gap[0],2))
      if nobar: held.stop_gap=None
      return r
    PA._feedback_stopped=fs
  return k,R.loop(**kw),gaps
if __name__=="__main__":
  with ProcessPoolExecutor(2) as ex:
    for k,r,g in ex.map(f,V.items()): print(k,"|","HEAD" if head else "BASE","kWh/3h",r['kwh'],"starts",r['starts'],"setmax",r['set_max'],"setlast",r['set_last'],"gaps",g)
