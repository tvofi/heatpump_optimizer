"""The house's sum is right, one room's share is not: what a supply temperature cannot see. Against today's code on the nameplate (9), two days, plan every 6 h and 2 h."""
from law import *
L=dict(worth=1,margin=1e-2)
A={"true":("R",1.,L),"r0x2":("R",(2.,.667,.667,.667),L),"r0x.5":("R",(.5,1.167,1.167,1.167),L),"r0x1.5":("R",(1.5,.833,.833,.833),L)}
if __name__=="__main__": table([(n,w,"water",f,9.,A,dict(days=2,every=float(sys.argv[1]))) for n in H2 for w in WX for f in ("open","at wanted")])
