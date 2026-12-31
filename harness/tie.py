"""Do the random walks stand exactly on the bound, and does the law ever refuse heat there?"""
import os,sys; os.environ['PKG']=os.environ['HOME']+'/w/v/base'; sys.argv=['x','0','1']
sys.path.insert(0,os.environ['HOME']+'/w'); import eq; from eq import *
cnt=dict(direct=0,unvalved=0,cold=0); wrong=[]
real=zp._direct_span; ru=zp._unvalved_flows
def d(span,now,stores,plan,books):
    out=real(span,now,stores,plan,books)
    if plan.limits is not None:
        k=plan.pump_heat.known[span.first:span.last,span.rows]; w=np.concatenate([now[None],out])[:-1]; L=plan.limits
        for a in range(len(k)):
            b=L.sure*(L.ceiling_c-w[a].max()); mx=k[a].max()
            cnt['direct']+= mx>0 and mx==b; cnt['cold']+= mx==0 and b<0
            if 0<mx<=b:
                c=plan.circuits
                o=max(float(np.max(vs.direct_excess_kw(sh*k[a],w[a][pl],sh*L.ua,L.ceiling_c,ms,plan.dt))) for sh,ms,pl in zip(c.share,c.masses,plan.places))
                if o>0: wrong.append((seed,o))
    return out
def u(p,shares,masses,limits,node,buffer,wood,pump,step,dt):
    cnt['unvalved']+= limits is not None and pump.max()>0 and pump.max()==limits.sure*(limits.ceiling_c-node.max())
    return ru(p,shares,masses,limits,node,buffer,wood,pump,step,dt)
zp._direct_span=d; zp._unvalved_flows=u
for seed in range(150): case(seed)
print(cnt,'refused below the bound',len(wrong),wrong[:6])
