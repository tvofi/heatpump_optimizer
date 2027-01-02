from law import *
L=dict(on=5,margin=1e-2)
A={"P bel1":("P",1.,{}),"law":("R",1.,L),"law.8":("R",.8,L)}
J=[("sun, evening fire",w,"water","open",9.,A,dict(days=d,every=e)) for w in ("thaw","spring") for d in (2,6) for e in (2.,.5)]
if __name__=="__main__":
  sp._lib()
  with Pool(3) as p:
   for j,r in zip(J,p.imap(row,J)): print(j[1],j[6],r['P'],*[f"{k}:{r[k]['d']:+7.2f} bill {r[k]['bill']:+.2f}/{r[k]['took']}" for k in A],r['s'],flush=True)
