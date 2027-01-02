from law import *
W=list(WX); F=("open","at wanted"); what=sys.argv[1] if len(sys.argv)>1 else ""; SL=["thick slab, short","slab 4, short","all slabs, sun","two slabs, sun","sun in one room","one small emitter","one leaky room"]
L=dict(on=5,margin=1e-2); M=("R",1.,L); D2,D6=dict(days=2),dict(days=6)
LY,TH=(1.15,.85),(.85,1.15)
G=dict(
 judge=[(n,w,"water",f,1.,{"approved":("R",1.,dict(nolast=True)),"last":("R",1.,{}),"m.3%":("R",1.,dict(margin=3e-3)),"on5":("R",1.,dict(on=5)),"law":M,"law m.1%":("R",1.,dict(on=5,margin=1e-3)),"law m1%":("R",1.,dict(on=5,margin=1e-2)),"law nolast":("R",1.,dict(on=5,margin=3e-3,nolast=True))},D6) for n in H2 for w in W for f in ("open",)],
 emit=[(n,w,"water",f,9.,{"name":("R",9.,L),"x1.5":("R",1.5,L),"true":M,"x0.8":("R",.8,L),"x0.65":("R",.65,L),"x0.5":("R",.5,L)},D2) for n in H2 for w in W for f in F],
 three=[(n,w,"water",f,3.,{"name3":("R",3.,L),"x2":("R",2.,L)},D2) for n in H2 for w in W for f in F],
 split=[(n,w,"water",f,9.,{"r0 x2":("R",(2.,1.,1.,1.),L),"r0 x.5":("R",(.5,1.,1.,1.),L),"r0 x3":("R",(3.,1.,1.,1.),L)},D2) for n in H2 for w in W for f in F],
 wrong=[(n,w,p,f,1.,{"law":M},dict(days=2,err=e)) for n in H2 for w in W for p in ("water","heat") for f in F for e in ((1.,1.),LY,TH)],
 half=[(n,w,"water",f,1.,{"law":M},dict(days=2,every=.5)) for n in H2 for w in ("spike","frost","spring","flat") for f in F],
)
if __name__=="__main__": table(G[what],3)
