from law import *
from grids import SL
A={"on5":("R",1.,dict(on=5,margin=1e-2)),"worth":("R",1.,dict(worth=1,margin=1e-2)),"worth0":("R",1.,dict(worth=1)),"worth.3":("R",1.,dict(worth=1,margin=3e-3))}
J=[(n,w,"water","open",1.,A,dict(days=6)) for n in SL for w in ("frost","cold","flat")]
if __name__=="__main__":
  sp._lib()
  with Pool(3) as p:
   for r in p.imap(row,J): print(f"{r['house']:20s}{r['weather']:6s}{r['P']:8.1f}",*[f"{k}:{r[k]['d']:+7.2f}/{r[k]['took']}" for k in A],r['s'],flush=True)
