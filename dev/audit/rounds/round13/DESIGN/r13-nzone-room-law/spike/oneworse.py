"""The one row of 792 that is worse, over more days, a plan every 30 min, and with the loss learner longer at it."""
from law import *
TH=(.85,1.15); L=dict(worth=1,margin=1e-2)
A={"law":("R",1.,L),"first":("R",1.,dict(margin=9.))}
WX.update(cold6=(-6,.6,1),cold10=(-10,.6,1))
J=[("one room wanted at 17",w,"heat","at wanted",1.,A,dict(days=d,err=TH,every=e)) for w,d,e in (("cold",2,2.),("cold",4,2.),("cold",6,2.),("cold",2,.5),("cold6",2,2.),("cold10",2,2.),("cold",6,.5))]
if __name__=="__main__":
  sp._lib()
  with Pool(3) as p:
   for j,r in zip(J,p.imap(row,J)): print(j[0],j[1],j[6],r['P'],*[f"{k}:{r[k]['d']:+7.2f}/{r[k]['took']} under {r[k]['under']:+.2f}" for k in A],r['s'],flush=True)
