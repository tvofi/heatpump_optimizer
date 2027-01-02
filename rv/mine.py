"""Reviewer's run: days that differ, in the designer's plant (kernel.c, law.choose unchanged). Planner sees the true next 24 h.
Costs are real money and comfort, no end credit, plus one credit after a plain last day at price 1. Against today's code and against the first plan."""
from law import *
B=BASE; FIREP=np.where((H2["equal rooms"]["ua"][0]>0)&(np.arange(N)*.5>=18)&(np.arange(N)*.5<22),1.,0.)
P0=(0,1,1)
#: a day: outdoor shift, sun, price level[, stove]
SC=dict(
 same=[P0]*5, prices_up=[(0,1,1),(0,1,1.5),(0,1,2.5),(0,1,4),P0], prices_down=[(0,1,4),(0,1,2.5),(0,1,1.5),(0,1,1),P0], one_dear=[P0,(0,1,4),P0,P0,P0],
 one_cheap=[(0,1,3),(0,1,.3),(0,1,3),(0,1,3),P0], frost_comes=[(4,.5,1),(0,.5,1),(-6,.5,1),(-9,.8,1.5),(0,1,1)], thaw_comes=[(-8,.6,1.5),(-4,.6,1),(3,1,1),(6,1.3,1),P0],
 sun_comes=[(-3,0,1),(-3,0,1),(0,1.4,1),(3,1.5,1),P0], sun_goes=[(3,1.5,1),(3,1.5,1),(-3,0,1),(-6,0,1.5),P0], cold=[(-6,.6,1)]*5)
def at(days,d,i0):
    a=[np.empty(N) for _ in range(3)]
    for w in range(N):
        o,s,l=days[min(d+(w<i0),len(days)-1)]; a[0][w]=B["OUT"][w]+o; a[1][w]=B["SUN"][w]*s; a[2][w]=B["PRICE"][w]*l
    sp.OUT,sp.SUN,sp.PRICE=a
def cost(s,h,r,st0,st1,pm):                                 # r[1] holds an end credit: take it out
    sl=h["slab"]>0; full=h["want"]+np.where(sl,h["ua"]*(h["want"]-sp.OUT[0])/sp.KSLAB,0)
    hw=h["want"]; T0,S0=(np.minimum(st0[0][0],hw),np.minimum(st0[1][0],full)) if st0 is not None else (hw,full)
    left=((T0-np.minimum(st1[0][0],hw))*h["cap"]).sum()+((S0-np.minimum(st1[1][0],full))*h["slab"]).sum()
    return float(r[1][0])-left*sp.PRICE.mean()/s.cop, left
def loop2(h0,arm,bel,days,every=2.,found="open",cop=None,loss=1.,warm=False,pump="water",err=(1.,1.),real=1.,**o):
    h=believed(h0,bel); k=dict(emerr=np.broadcast_to(real/np.asarray(bel,float),K),err=err)
    if pump=="water": k["cmd"]="today" if arm=="P" else "shift"
    f=sp.found_of(h,found); part=int(round(every/DT)); st=stand=last=None; z=np.ones(K)*loss; acc=np.zeros(K); dr=np.zeros(K); bill=comf=under=0.; took=set(); nt=0; pd=[]
    for b in range(len(days)*N//part):
        d,i0=divmod(b*part,N); at(days,d,i0)
        if i0%(N//4)==0: stand=None
        s=sp.Case(h,"direct",st=st,i0=i0,cop=cop,stand=stand,loss=z,found=sp.FREE if arm=="P" else f)
        if arm=="R":
            r,x,c=choose(s,None if last is None else roll_last(last,s,i0,part),o)
            if c is not s.free: took.add(d); nt+=1
            c=np.array(c,float); last=(x,c.copy(),s.blk,i0); c[0]=c[0] if stand is None else np.maximum(c[0],stand); stand=c[0]
        else: x,c=s.x0,(np.tile(f,(s.nb,1)) if arm=="P" else s.free)
        r=s.eval(x,c,track=True,n=part,**k); m=s.eval(x,c,track=True,n=part,**({"cmd":k["cmd"]} if "cmd" in k else {}))
        acc+=(r[5]-m[5])[0,part-1]*h["cap"]; dr+=(h["ua"]*(r[5][0,:part]-sp.OUT[(np.arange(part)+i0)%N][:,None])).sum(0)*DT
        if (b+1)*part%(N//4)==0: z=np.clip(z-acc/np.maximum(dr,1e-6),.3,3.); acc[:]=0; dr[:]=0
        bl,_=cost(s,h,r,st,r[8],1); bill+=bl; comf+=float(r[2][0]); under+=float(r[4][0]); st=r[8]
        if i0+part==N: pd.append(bill+comf)
    if warm: return z
    at([P0],0,0); hw=h["want"]; full=hw+np.where(h["slab"]>0,h["ua"]*(hw-sp.OUT[0])/sp.KSLAB,0)
    end=((hw-np.minimum(st[0][0],hw))*h["cap"]).sum()+((full-np.minimum(st[1][0],full))*h["slab"]).sum()
    return dict(J=bill+comf+end*sp.PRICE.mean()/cop,bill=bill,under=under,days=len(took),n=nt,pd=pd)
def job(a):
    n,sc,kw=a; t=time.time(); kw=dict(kw); days=kw.pop("plan",None) or SC[sc]; h=H2[n]; at(days,0,0); cop=sp.Case(believed(h,1.),"direct").cop
    bel=kw.pop("bel",1.); L=dict(worth=1,margin=1e-2)
    z=loop2(h,"P",bel,[days[0]]*2,cop=cop,warm=True,**kw); out=dict(house=n,sc=sc,**{k:v for k,v in kw.items()})
    P=loop2(h,"P",bel,days,cop=cop,loss=z,**kw); F=loop2(h,"R",bel,days,cop=cop,loss=z,margin=9.,**kw); out.update(P=round(P["J"],1),F=round(F["J"]-P["J"],2))
    for tag,o in dict(law=L,margin=dict(margin=1e-2)).items():
        r=loop2(h,"R",bel,days,cop=cop,loss=z,**kw,**o); q=np.array(r["pd"])-np.array(F["pd"])
        out[tag]=dict(vsP=round(r["J"]-P["J"],2),vsF=round(r["J"]-F["J"],2),bill=round(r["bill"]-F["bill"],2),under=round(r["under"]-F["under"],2),days=r["days"],n=r["n"],cum=[round(float(v),1) for v in q])
    out["s"]=round(time.time()-t); return out
def main(jobs):
    sp._lib(); got=[]
    with Pool(4) as p:
        for r in p.imap_unordered(job,jobs,chunksize=1): got.append(r); print(json.dumps(r),flush=True)
    for tag in ("law","margin"):
        for b in ("vsP","vsF"):
            d=np.array([r[tag][b] for r in got]); w=got[int(d.argmax())]; print(f"# {tag} {b} n={len(d)} mean {d.mean():+.2f} worst {d.max():+.2f} of {w['P']} ({w['house']}, {w['sc']}) worse by over 1: {(d>1).sum()}, over 1%: {sum(x>.01*r['P'] for x,r in zip(d,got))}")
if __name__=="__main__":
    w=sys.argv[1]
    if w=="t": main([("sun in one room","prices_up",{}),("thick slab, short","frost_comes",{}),("sun, evening fire","prices_down",{}),("one small emitter","sun_goes",{})])
    if w=="days": main([(n,s,{}) for n in ("thick slab, short","slab 4, short","all slabs, sun","two slabs, sun","sun in one room","sun, evening fire") for s in ("prices_up","prices_down","frost_comes","thaw_comes","sun_goes")])
    if w=="six": main([(n,s,dict(every=6.)) for n in H2 for s in SC])
    if w=="weak": main([(n,s,dict(every=6.,bel=.8)) for n in H2 for s in ("prices_up","prices_down","frost_comes","thaw_comes","sun_goes")])
    if w=="ten":
        g=np.random.default_rng(7); J=[]
        for q in range(3):
            o=np.cumsum(g.normal(0,2.5,10)); o-=o.mean(); d=[(float(a+[-4,0,4][q]),float(s),float(p)) for a,s,p in zip(o,g.uniform(0,1.5,10),g.uniform(.5,2.,10))]
            J+=[(n,f"ten{q}",dict(every=6.,plan=d)) for n in H2]
        main(J)
