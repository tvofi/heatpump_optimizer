import json,sys,numpy as np,collections
R=[json.loads(x) for x in open(sys.argv[1])]; H=range(24)
eve=[1.0 if 17<=h<22 else .2 for h in H]; T=lambda t:np.array(eve if t.startswith('eve') else [0.]*24 if t=='none' else [float(t[4:])]*24)
L={(d['lay'],d['truth'],d['seed']):d['res'] for d in R if d['kind']=='learn'}; C={(d['lay'],d['truth'],d['seed'],d['arm']):d['score'] for d in R if d['kind']=='score'}
n=[d['sec'] for d in R if d['kind']=='score']; print('learn',len(L),'score',len(C),'sec/score',np.mean(n).round(1) if n else None,'ended',R[-1]['kind']=='end')
print('row | gains err all-day kW base>head | 9-14h mean base>head (truth) | scale err % base>head')
for l in('one','two','groups'):
  for t in dict.fromkeys(k[1] for k in L):
    c=[L[k] for k in L if k[:2]==(l,t)]; tl=1.25 if '1.25' in t else .8 if '0.8' in t and 'loss' in t else 1.
    e=lambda a:np.mean([np.abs(np.array(r[a][1])-T(t)).mean() for r in c]); d=lambda a:np.mean([np.mean(r[a][1][9:15]) for r in c]); s=lambda a:np.mean([abs(r[a][0]/tl-1) for r in c])*100
    print(f"{l:6} {t:13} | {e('base'):.3f} > {e('head'):.3f} | {d('base'):.3f} > {d('head'):.3f} ({T(t)[9]:.1f}) | {s('base'):.2f} > {s('head'):.2f}")
if C:
  print('\nscore, mean per row: head-base (sd, n) | null-base (sd) | base score, truth score | bill d, comfort d, end d, starts d, steps under d, worst over d'); al=collections.defaultdict(list)
  for l in('one','two','groups'):
    for t in dict.fromkeys(k[1] for k in L):
      s=[k[2] for k in C if k[:2]==(l,t) and k[3]=='base' and (l,t,k[2],'null') in C and ((l,t,k[2],'head') in C or L[l,t,k[2]]['base']==L[l,t,k[2]]['head'])]
      if not s: continue
      b=np.array([C[l,t,x,'base'] for x in s]); h=np.array([C.get((l,t,x,'head'),C[l,t,x,'base']) for x in s]); u=np.array([C[l,t,x,'null'] for x in s]); D=h-b; N=u-b; al[l]+=[(D[i,0],N[i,0]) for i in range(len(s))]
      sd=lambda v:v.std(ddof=1) if len(v)>1 else float('nan'); tr=C.get((l,t,0,'true'),[float('nan')])[0]
      print(f"{l:6} {t:13} {D[:,0].mean():+.3f} (sd {sd(D[:,0]):.3f}, n {len(s)}) | {N[:,0].mean():+.3f} (sd {sd(N[:,0]):.3f}) | {b[:,0].mean():.2f}, {tr:.2f} | "+' '.join(f'{x:+.2f}' for x in D[:,1:].mean(0)))
  for l,v in al.items(): v=np.array(v); print(l,'all rows head-base',v[:,0].mean().round(3),'se',(v[:,0].std(ddof=1)/len(v)**.5).round(3),'null',v[:,1].mean().round(3),'se',(v[:,1].std(ddof=1)/len(v)**.5).round(3))
