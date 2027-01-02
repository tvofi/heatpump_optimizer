/* The minute plant of bare.py: rooms, water and valves, one house, one call. Physics as kernel.c (a 15-minute step there).
   kind: 0 no valve of ours, always open; 1 a thermostat, clip((z-T)/band+0.5); 2 a bare valve, open or shut, moved by us. */
#include <math.h>
#include <string.h>
#define MN(a,b) ((a)<(b)?(a):(b))
#define MX(a,b) ((a)>(b)?(a):(b))
#define KM 8
#define NV 9
static double clip(double x,double a,double b){return x<a?a:x>b?b:x;}
typedef struct{double pmax,ct,tmax,wmax,ks,band,link,fire,cl,need,res,news,travel,tick,standing,head,reserve,every,pulse,least,most,shift,order;}P;
/* vs, per room: 0 told (1 open), 1 position, 2 last reading, 3 its age (min), and from which minute 4 the sensor is dead, 5 the valve is stuck, 6 the valve is silent; 7 minutes shut in a row; 8 minutes it still stays open for the flow */
void sim(int K,int N,int n,int i0,int lay,int cmd,int alive,const P*c,const int*kind,
 const double*OUT,const double*PRICE,const double*SUN,const double*FIRE,const double*ua,const double*uap,const double*em,const double*emb,
 const double*cap,const double*want,const double*slab,const double*sun,const double*heat,const double*ceil,const double*tgt,
 double*T,double*S,double*tk_,double*vs,double*out,double*rm,double*log){
 double dt=1.0/60,share[KM],es=0,ebs=0,tk=*tk_,bill=0,comf=0,under=0,el=0,used=0,low=1,lowm=0,refused=0,tcmd=0,hot=0,wmaxseen=0;
 for(int k=0;k<K;k++){es+=em[k];ebs+=emb[k];}for(int k=0;k<K;k++)share[k]=em[k]/es;
 for(int i=0;i<n;i++){int w=(i+i0)%N;const double*z=ceil+i*K;double ht=heat[i],ext=c->fire*FIRE[w];
  for(int m=0;m<30;m++){int M=i*30+m,changed=m==0;
   double node[KM],o[KM],g[KM],Q[KM],tot=0,gn=0,so=0,q,p,tw;
   for(int k=0;k<K;k++){double*v=vs+k*NV;node[k]=slab[k]>0?S[k]:T[k];
    if(M<v[4]&&fabs(T[k]-v[2])>=c->res){v[2]=c->res>0?round(T[k]/c->res)*c->res:T[k];v[3]=0;}else v[3]+=1;
    if(v[8]>0)v[8]-=1;}
   if(alive&&M%(int)c->tick==0){int op_[KM];double st=0,big=0;
    for(int k=0;k<K;k++){double*v=vs+k*NV;if(kind[k]!=2)continue;
     int op=(int)v[0];
     if(v[2]>=z[k]+c->band/2-1e-9)op=0;else if(v[2]<=z[k]-c->band/2+1e-9)op=1;
     if(c->news>0&&v[3]>c->news*60)op=1;
     if(c->every>0&&v[7]>c->every*60)op=1;
     if(ext>0||v[8]>0)op=1;
     op_[k]=op;}
    /* the sum: what stands open by itself; a valve that does not answer counts 0; `standing`: a thermostat counts 0 too */
    for(int k=0;k<K;k++){double*v=vs+k*NV;double x=0;
     if(kind[k]==0)x=share[k];else if(kind[k]==1)x=c->standing?0:share[k]*clip((z[k]-T[k])/c->band+0.5,0,1);
     else if(M<v[6])x=op_[k]?share[k]:0;
     st+=x;big=MX(big,x);}
    /* `most`: no more rooms lowered at once than this (0: no limit); a silent valve that was told to lower counts. The same loop opens for it */
    int down=0;for(int k=0;k<K;k++)if(kind[k]==2)down+=M<vs[k*NV+6]?!op_[k]:vs[k*NV]<0.5;
    while(st-(c->reserve?big:0)<c->need-1e-9||(c->most>0&&down>(int)c->most)){int b=-1;double bv=1e9;
     for(int k=0;k<K;k++)if(kind[k]==2&&!op_[k]&&M<vs[k*NV+6]&&(c->order<0?-1:1)*(vs[k*NV+2]-z[k])<bv){bv=(c->order<0?-1:1)*(vs[k*NV+2]-z[k]);b=k;}
     if(b<0)break;op_[b]=1;down-=1;vs[b*NV+8]=360-(w*30+m)%360;st+=share[b];big=MX(big,share[b]);}
    for(int k=0;k<K;k++)if(kind[k]==2){double*v=vs+k*NV;if(op_[k]!=(int)v[0]){v[0]=op_[k];rm[k*4]+=1;changed=1;}}
   }
   for(int k=0;k<K;k++){double*v=vs+k*NV;
    if(kind[k]==0)o[k]=1;else if(kind[k]==1)o[k]=clip((z[k]-T[k])/c->band+0.5,0,1);
    else{if(alive&&M<v[5]&&M<v[6])v[1]+=clip(MX(v[0],c->least)-v[1],-1/c->travel,1/c->travel);o[k]=v[1];
     if(v[0]<0.5){rm[k*4+1]+=1;v[7]+=1;}else if(c->every<=0||v[7]<=0)v[7]=0;else{v[7]=v[7]>c->every*60?c->every*60:v[7];v[7]-=c->every*60/MX(c->pulse,1);if(v[7]<0)v[7]=0;}}
    so+=share[k]*o[k];g[k]=o[k]*em[k];tot+=g[k];gn+=g[k]*node[k];}
#define ROOM(t) MX(tot*(t)-gn,0)
   if(lay==0){double wm=c->wmax;
    if(c->head>=0){double en=0;for(int k=0;k<K;k++)en+=emb[k]*node[k];wm=MN((ht+ext+en)/ebs+c->head*(1-ht/c->pmax),c->wmax);}
    double rw=ROOM(c->wmax),flr=MN(ext,rw);
    if(cmd==0)q=MN(ht+ext,MX(ROOM(wm),flr));
    else{if(cmd==3){double a=0,b=0;for(int k=0;k<K;k++){a+=uap[k]*MX(want[k]-OUT[w],0);b+=emb[k]*want[k];}tcmd=MN((a+b)/ebs+c->shift,c->wmax);}
     else if(changed){double t=0,x=0;for(int k=0;k<K;k++){double gb=emb[k]*(cmd==1?o[k]:1);t+=gb;x+=gb*node[k];}
      tcmd=MN(t>1e-6?(ht+ext+x)/MX(t,1e-6):wm,wm);if(ht<0.02)tcmd=0;}
     q=MX(MN(ROOM(tcmd),c->pmax+ext),flr);}
    p=MX(q-ext,0);refused+=dt*(ext-MN(ext,rw));tw=tot>1e-6?(q+gn)/MX(tot,1e-6):c->wmax;
    for(int k=0;k<K;k++)Q[k]=g[k]*(tw-node[k]);
   }else{double t=tgt[i],in=MN(tk,t+c->cl*(t-OUT[w])),sq=0;
    if(cmd==3){double a=0;for(int k=0;k<K;k++)a+=uap[k]*MX(want[k]-OUT[w],0);ht=MN(a*1.1,c->pmax);}
    for(int k=0;k<K;k++){Q[k]=g[k]*MX(in-node[k],0);sq+=Q[k];}
    p=MN(ht,MX(c->tmax-tk,0)*c->ct/dt);tk+=dt*(p+ext-sq-0.002*(tk-20))/c->ct;tw=tk;q=MX(p,sq);}
   wmaxseen=MX(wmaxseen,tw);
   double cop=clip(0.45*(tw+276)/MX(tw+8-OUT[w],12),1,7),mean=0,cd=0,cu=0;
   for(int k=0;k<K;k++)mean+=T[k];mean/=K;
   for(int k=0;k<K;k++){double air=slab[k]>0?c->ks*(S[k]-T[k]):Q[k];
    if(slab[k]>0)S[k]+=dt*(Q[k]-c->ks*(S[k]-T[k]))/slab[k];
    T[k]+=dt*(air-ua[k]*(T[k]-OUT[w])+sun[k]*SUN[w]+c->link*(mean-T[k]))/cap[k];
    double d=MX(want[k]-T[k],0),u=MX(T[k]-want[k]-2,0);cd+=d*d+u*u;cu+=d;
    rm[k*4+2]=MN(rm[k*4+2],T[k]);rm[k*4+3]+=dt*d;if(log){log[M*2*K+k]=T[k];log[M*2*K+K+k]=o[k];}}
   double e=p/cop;bill+=dt*PRICE[w]*e;el+=dt*e;used+=dt*p;
   if(q>0.2){low=MN(low,so);hot+=1;if(so<c->need-0.02)lowm+=1;}
   comf+=5*dt*cd/K;under+=dt*cu/K;}}
 *tk_=tk;out[0]=bill;out[1]=comf;out[2]=under;out[3]=low;out[4]=lowm;out[5]=refused;out[6]=el;out[7]=used;out[8]=hot;out[9]=wmaxseen;}
