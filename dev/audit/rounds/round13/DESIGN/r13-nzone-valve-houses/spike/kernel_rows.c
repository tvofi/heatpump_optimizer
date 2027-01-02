/* The valve layout of kernel.c (design/r13-per-room-r5), sixteen rows of the batch side by side: the same operations in
   the same order, so the same numbers; `valve_houses.py check` compares the two. Two additions: the curve may be shifted
   by c[13] kelvin while every room is under the valve's target plus c[14] (`valve_store.shifted_flow_set`), and the tank and the
   pump's heat of every half hour are returned. */
#define MN(a,b) ((a)<(b)?(a):(b))
#define MX(a,b) ((a)>(b)?(a):(b))
#define KM 8
#define R 16
#define ROWS for(int r=0;r<R;r++)
static inline double clip(double x,double a,double b){return x<a?a:x>b?b:x;}
/* c: DT PMAX C_TANK TANK_MAX WATER_MAX KSLAB copend band floor link fire curve_slope pricemean curve_shift over */
void rows(int B,int N,int K,int SUB,int n,int i0,const double*c,
 const double*OUT,const double*PRICE,const double*SUN,const double*FIRE,
 const double*ua,const double*uap,const double*em,const double*cap,const double*want,const double*slab,const double*sun,
 const double*heat,const double*ceil,const double*tgt,double*T_,double*S_,double*tk_,double*out,double*Ts,double*tank,double*Hs){
 double DT=c[0],CT=c[2],TMAX=c[3],KS=c[5],copend=c[6],band=c[7],link=c[9],fire=c[10],cl=c[11],pm=c[12],sh=c[13],over=c[14],dt=DT/SUB;
 double share[KM],es=0,full[KM];for(int k=0;k<K;k++)es+=em[k];for(int k=0;k<K;k++)share[k]=em[k]/es;
 for(int k=0;k<K;k++)full[k]=want[k]+(slab[k]>0?uap[k]*(want[k]-OUT[0])/KS:0);
 for(int b0=0;b0<B;b0+=R){
  int id[R];ROWS id[r]=b0+(r<B-b0?r:B-b0-1);
  double T[KM][R],S[KM][R],T0[KM][R],S0[KM][R],tk[R],tk0[R],bill[R],comf[R],under[R],low[R],used[R],el[R];
  ROWS{tk[r]=tk0[r]=tk_[id[r]];bill[r]=comf[r]=under[r]=used[r]=el[r]=0;low[r]=1;}
  for(int k=0;k<K;k++)ROWS{T[k][r]=T_[id[r]*K+k];S[k][r]=S_[id[r]*K+k];T0[k][r]=MN(T[k][r],want[k]);S0[k][r]=MN(S[k][r],full[k]);}
  for(int i=0;i<n;i++){
   int w=(i+i0)%N;double ext=fire*FIRE[w],ot=OUT[w],pr=PRICE[w],sn=SUN[w],ht[R],t[R],z[KM][R],u0[R];
   ROWS{ht[r]=heat[(long)id[r]*N+i];t[r]=tgt[(long)id[r]*N+i];u0[r]=used[r];}
   for(int k=0;k<K;k++)ROWS z[k][r]=ceil[((long)id[r]*N+i)*K+k];
   for(int s=0;s<SUB;s++){
    double Q[KM][R],in[R],hot[R],so[R],sq[R],mean[R],cd[R],cu[R],p[R];
    ROWS{so[r]=sq[r]=mean[r]=cd[r]=cu[r]=0;hot[r]=-1e9;}
    for(int k=0;k<K;k++)ROWS hot[r]=MX(hot[r],T[k][r]);
    ROWS in[r]=MN(tk[r],t[r]+cl*(t[r]-ot)+(hot[r]<t[r]+over?sh:0.0));
    for(int k=0;k<K;k++){double*a=slab[k]>0?S[k]:T[k],ek=em[k],sk=share[k];
     ROWS{double o=clip((z[k][r]-T[k][r])/band+0.5,0,1);so[r]+=sk*o;Q[k][r]=o*ek*MX(in[r]-a[r],0);}
     ROWS sq[r]+=Q[k][r];}
    ROWS{p[r]=MN(ht[r],MX(TMAX-tk[r],0)*CT/dt);tk[r]=tk[r]+dt*(p[r]+ext-sq[r]-0.002*(tk[r]-20))/CT;}
    for(int k=0;k<K;k++)ROWS mean[r]+=T[k][r];
    ROWS mean[r]/=K;
    for(int k=0;k<K;k++){double sl=slab[k],uk=ua[k],su=sun[k],ck=cap[k],wk=want[k];
     if(sl>0)ROWS{double air=KS*(S[k][r]-T[k][r]);S[k][r]+=dt*(Q[k][r]-KS*(S[k][r]-T[k][r]))/sl;
       T[k][r]+=dt*(air-uk*(T[k][r]-ot)+su*sn+link*(mean[r]-T[k][r]))/ck;}
     else ROWS T[k][r]+=dt*(Q[k][r]-uk*(T[k][r]-ot)+su*sn+link*(mean[r]-T[k][r]))/ck;
     ROWS{double d=MX(wk-T[k][r],0),u=MX(T[k][r]-wk-2,0);cd[r]+=d*d+u*u;cu[r]+=d;}}
    ROWS{double cop=clip(0.45*(tk[r]+276)/MX(tk[r]+8-ot,12),1,7),e=p[r]/cop;
     bill[r]+=dt*pr*e;el[r]+=dt*e;used[r]+=dt*p[r];low[r]=p[r]>0.2?MN(low[r],so[r]):low[r];
     comf[r]+=5*dt*cd[r]/K;under[r]+=dt*cu[r]/K;}}
   if(Ts)for(int r=0;r<R&&r<B-b0;r++){for(int k=0;k<K;k++)Ts[((long)id[r]*N+i)*K+k]=T[k][r];tank[(long)id[r]*N+i]=tk[r];Hs[(long)id[r]*N+i]=used[r]-u0[r];}}
  for(int r=0;r<R&&r<B-b0;r++){double left=0;
   for(int k=0;k<K;k++)left+=(T0[k][r]-MN(T[k][r],want[k]))*cap[k]+(S0[k][r]-MN(S[k][r],full[k]))*slab[k];
   left+=(tk0[r]-tk[r])*CT;double end=left*pm/copend,*q=out+(long)id[r]*6;
   for(int k=0;k<K;k++){T_[id[r]*K+k]=T[k][r];S_[id[r]*K+k]=S[k][r];}tk_[id[r]]=tk[r];
   q[0]=bill[r]+end+comf[r];q[1]=bill[r]+end;q[2]=comf[r];q[3]=low[r];q[4]=under[r];q[5]=used[r]/MX(el[r],1e-9);}}
}
