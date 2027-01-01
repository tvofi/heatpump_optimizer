import sys,json
import rev_loop as R
from concurrent.futures import ProcessPoolExecutor
head='gap_k' in open(R.PA.__file__).read()
V={}
for st in (.5,1.):
  for cap in (.12,.4,1.2):
    for b in (0.,.4):
      k=dict(step=st,sensor=.1,stop_k=.5,start_k=.5,loss=.06,cap=cap,bias=b,minutes=120)
      V[f"step{st} cap{cap} bias{b}"]=k
      V[f"step{st} cap{cap} bias{b} "+("ABLATED" if head else "KILL@3")]={**k,**(dict(abl=True) if head else dict(kill=3))}
def f(i): return i[0],R.loop(**i[1])
if __name__=="__main__":
  with ProcessPoolExecutor(2) as ex:
    for k,r in ex.map(f,V.items()): print("HEAD" if head else "BASE",k,"kWh/2h",r['kwh'],"starts",r['starts'],"setmax",r['set_max'],"setlast",r['set_last'])
