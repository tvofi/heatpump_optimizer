import sys,json
import rev_loop as R
from concurrent.futures import ProcessPoolExecutor
V={}
for st in (.5,1.,2.):
  for sk in (.5,.7,.9,1.0,1.2,1.5):
    for loss in (.04,.06,.1):
      for start in (.5,1.,2.): V[f"{st},{sk},{loss},{start}"]=dict(step=st,sensor=.1,stop_k=sk,start_k=start,loss=loss)
def f(i): return i[0],R.loop(**i[1])
if __name__=="__main__":
  with ProcessPoolExecutor(2) as ex: print(json.dumps(dict(ex.map(f,V.items()))))
