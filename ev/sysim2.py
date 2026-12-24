"""The house fold driven through a dark-only winter with refused intervals: head as built against skipping where no
earlier dT is lent once the fit has opened. python sysim.py from a tree root; prints learned/true UA error and gains error."""
import sys,itertools
sys.path[:0]=["tests/hastub","custom_components"]
from datetime import datetime,timedelta,timezone
import numpy as np
from heatpump_optimizer import fabric_learning as F, thermal_model as tm
from dataclasses import replace
P=tm.ThermalParameters(); base,C=F.house_loss_terms(P)
def run(seed,mins,noise,quant,brk,dark,days=60,mode="head",swing=4.,syn=4.,true=1.3,start=1.0,shape=True):
    r=np.random.default_rng(seed); dt=mins/60; n=int(days*24/dt); t0=datetime(2026,1,1,tzinfo=timezone.utc)
    G=np.full(24,.35); 
    if shape: G[17:23]=.9; G[0:6]=.15
    a=np.exp(-dt/48); s=0.; T=21.; scale=start; prof=None; m=F.JointGainsMoments(); cnt=0; fb=0; opened=False; tail=[]
    rd=lambda x:(round((x+r.normal(0,noise))/quant)*quant if quant else x+r.normal(0,noise))
    Tm=rd(T)
    for k in range(n):
        t=t0+timedelta(hours=k*dt); h=t.hour
        s=a*s+np.sqrt(1-a*a)*syn*r.normal(); To=-2+s+swing*np.sin(2*np.pi*((k*dt)%24-9)/24)
        want=21+.5*np.sin(2*np.pi*k*dt/31); Q=np.clip(true*base*(21-To)-G[h]+C*(want-T)*.3,0,12)
        g_cur=prof[h] if prof is not None else P.internal_gains
        T2=T+dt/C*(Q+G[h]-true*base*(T-To)); T2m=rd(T2)
        pred=Tm+dt/C*(Q+g_cur-scale*base*(Tm-To)); res=T2m-pred; dT=Tm-To
        if (dark is None or h>=dark[0] or h<dark[1]) and r.random()>=brk and dT>=6:
            j=F.fold_joint_heat_loss_and_gains(m,scale,prof,P,t,res,dT,dt)
            if j is not None: scale,prof=j; opened=True
            elif mode=="head" or not opened:
                fb+=opened
                if cnt>=F.JOINT_GAINS_MIN_SAMPLES*.6: prof=F.fold_internal_gains(prof,P,t,res,dt)
                st=F.fold_house_heat_loss(scale,P,res,dT,dt)
                if st: scale=st[1]
            cnt+=1
        if k>n*.6: tail.append(scale/true-1)
        T,Tm=T2,T2m
    ok=[h for h in range(24) if dark is None or h>=dark[0] or h<dark[1]]
    return np.mean(tail),np.std(tail),np.abs(tail).max(),np.mean(np.abs(np.array(prof)[ok]-G[ok])) if prof is not None else np.nan,fb/cnt,opened

import os
CELLS={"30/ref0":(30,.1,0,0),"30/ref.3":(30,.1,0,.3),"30/ref.6":(30,.1,0,.6),"30/quant .1 only":(30,.0,.1,.3),"10/ref.3":(10,.1,0,.3),"60/ref.3":(60,.1,0,.3),"120":(120,.05,0,.3),"no noise":(30,0,0,.3)}
for name,c in CELLS.items():
    for label,kw in (("",{}),(" calm",dict(syn=1.5,swing=2.)),(" flat gains",dict(shape=False))):
        R=np.array([run(s,*c,(16,8),**kw)[:5] for s in range(4)],float)
        print(f"{name+label:28s} mean|bias| {np.abs(R[:,0]).mean():.3f} mean {R[:,0].mean():+.3f} worst {R[:,2].max():.3f} gains err {np.nanmean(R[:,3]):.3f}",flush=True)
