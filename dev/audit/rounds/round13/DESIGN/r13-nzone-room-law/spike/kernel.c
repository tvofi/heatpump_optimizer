/* The rollout of spike.py `run`, one row of the batch at a time, for speed. spike.py `check` compares the two. */
#include <math.h>
#define MN(a,b) ((a)<(b)?(a):(b))
#define MX(a,b) ((a)>(b)?(a):(b))
#define KM 8
static double clip(double x,double a,double b){return x<a?a:x>b?b:x;}
/* c: DT SUB PMAX C_TANK TANK_MAX WATER_MAX KSLAB copend band floor link fire curve_loss pricemean, then K least openings (0: a thermostat) */
void roll(int B,int N,int K,int SUB,int n,int i0,int nb,int lay,int cmd,int hashead,double head,const double*c,
 const double*OUT,const double*PRICE,const double*SUN,const double*FIRE,
 const double*ua,const double*uap,const double*em,const double*emb,const double*cap,const double*want,const double*slab,const double*sun,
 const double*heat,const double*ceil,const double*tgt,double*T_,double*S_,double*tk_,
 double*out,double*Ts,double*lift){
 double DT=c[0],PMAX=c[1],CT=c[2],TMAX=c[3],WMAX=c[4],KS=c[5],copend=c[6],band=c[7],flo=c[8],link=c[9],fire=c[10],cl=c[11],pm=c[12],dt=DT/SUB;
 double share[KM],es=0,ebs=0;for(int k=0;k<K;k++){es+=em[k];ebs+=emb[k];}for(int k=0;k<K;k++)share[k]=em[k]/es;
 for(int b=0;b<B;b++){
  double*T=T_+b*K,*S=S_+b*K,tk=tk_[b],tk0=tk,T0[KM],full[KM],S0[KM],up=0,bill=0,comf=0,under=0,low=1,used=0,el=0;
  const double*hb=heat+b*N,*cb=ceil+(long)b*N*K,*tb_=tgt+b*N;
  for(int k=0;k<K;k++){full[k]=want[k]+(slab[k]>0?uap[k]*(want[k]-OUT[0])/KS:0);T0[k]=MN(T[k],want[k]);S0[k]=MN(S[k],full[k]);}
  for(int i=0;i<n;i++){
   int w=(i+i0)%N;const double*z=cb+i*K;double ht=hb[i],ext=fire*FIRE[w],tcmd=0;
   if(i*nb*2%(2*N)<nb*2)up=0;
   for(int s=0;s<SUB;s++){
    double node[KM],o[KM],g[KM],Q[KM],tot=0,gn=0,tw,q,p,so=0;
    for(int k=0;k<K;k++){node[k]=slab[k]>0?S[k]:T[k];o[k]=clip((z[k]-T[k])/band+0.5,c[13+k],1);so+=share[k]*o[k];}
    if(flo>0&&lay==0){
     if(so<flo){double a=0,d=12;for(int j=0;j<14;j++){double m=(a+d)/2,x=0;for(int k=0;k<K;k++)x+=share[k]*clip((z[k]+m-T[k])/band+0.5,c[13+k],1);if(x>=flo)d=m;else a=m;}up=MX(up,d);}
     so=0;for(int k=0;k<K;k++){o[k]=clip((z[k]+up-T[k])/band+0.5,c[13+k],1);so+=share[k]*o[k];}
     if(lift)lift[b*N+i]=up;}
    for(int k=0;k<K;k++){g[k]=o[k]*em[k];tot+=g[k];gn+=g[k]*node[k];}
#define ROOM(t) MX(tot*(t)-gn,0)
    if(lay==0){
     double wm=WMAX;if(hashead){double en=0;for(int k=0;k<K;k++)en+=emb[k]*node[k];wm=MN((ht+ext+en)/ebs+head*(1-ht/PMAX),WMAX);}
     double rw=ROOM(WMAX),flr=MN(ext,rw);
     if(cmd==0){double r=ROOM(wm);q=MN(ht+ext,MX(r,flr));}
     else{if(s==0){double t=0,x=0;for(int k=0;k<K;k++){double gb=emb[k]*(cmd==1?o[k]:1);t+=gb;x+=gb*node[k];}
       tcmd=MN(t>1e-6?(ht+ext+x)/MX(t,1e-6):wm,wm);
       if(cmd>=3){double ta=0,xa=0,tf=0,xf=0,to=0,xo=0;for(int k=0;k<K;k++){ta+=em[k];xa+=em[k]*node[k];tf+=emb[k];xf+=emb[k]*node[k];to+=emb[k]*o[k];xo+=emb[k]*o[k]*node[k];}
        double all=(ht+ext+xa)/ta,sh=0;if(cmd==3)sh=to>1e-6?MX((ht+ext+xo)/to-(ht+ext+xf)/tf,0):WMAX;tcmd=MN(all+sh,wm);}
       if(ht<0.02)tcmd=0;}
      double r=ROOM(tcmd);q=MX(MN(r,PMAX+ext),flr);}
     p=MX(q-ext,0);tw=tot>1e-6?(q+gn)/MX(tot,1e-6):WMAX;
     for(int k=0;k<K;k++)Q[k]=g[k]*(tw-node[k]);
    }else{double t=tb_[i],in=MN(tk,t+cl*(t-OUT[w])),sq=0;
     for(int k=0;k<K;k++){Q[k]=g[k]*MX(in-node[k],0);sq+=Q[k];}
     p=MN(ht,MX(TMAX-tk,0)*CT/dt);tk=tk+dt*(p+ext-sq-0.002*(tk-20))/CT;tw=tk;q=p;}
    double cop=clip(0.45*(tw+276)/MX(tw+8-OUT[w],12),1,7),mean=0;
    for(int k=0;k<K;k++)mean+=T[k];mean/=K;
    double cd=0,cu=0;
    for(int k=0;k<K;k++){double air=slab[k]>0?KS*(S[k]-T[k]):Q[k];
     if(slab[k]>0)S[k]+=dt*(Q[k]-KS*(S[k]-T[k]))/slab[k];
     T[k]+=dt*(air-ua[k]*(T[k]-OUT[w])+sun[k]*SUN[w]+link*(mean-T[k]))/cap[k];
     double d=MX(want[k]-T[k],0),u=MX(T[k]-want[k]-2,0);cd+=d*d+u*u;cu+=d;}
    double e=p/cop;bill+=dt*PRICE[w]*e;el+=dt*e;used+=dt*p;if(q>0.2)low=MN(low,so);
    comf+=5*dt*cd/K;under+=dt*cu/K;}
   if(Ts)for(int k=0;k<K;k++)Ts[((long)b*N+i)*K+k]=T[k];}
  double left=0;for(int k=0;k<K;k++)left+=(T0[k]-MN(T[k],want[k]))*cap[k]+(S0[k]-MN(S[k],full[k]))*slab[k];
  if(lay)left+=(tk0-tk)*CT;double end=left*pm/copend;tk_[b]=tk;
  double*r=out+b*6;r[0]=bill+end+comf;r[1]=bill+end;r[2]=comf;r[3]=low;r[4]=under;r[5]=used/MX(el,1e-9);}
}
