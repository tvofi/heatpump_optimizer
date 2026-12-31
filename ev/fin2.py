exec(open('fin.py').read())
K=collections.Counter((cat(r)[8:],kind(r),r['hascomms']) for r in lost); print('KIND',K)
pub=[r for r in lost if kind(r)=='published']; sup=[r for r in lost if kind(r)=='superseded']
core=[r for r in lost if kind(r) in('none','replaced-seat') and r['hascomms']]
upper=[r for r in lost if kind(r)!='published']
for lab,S in (('central',core),('upper',upper)):
  print(lab,len(S),collections.Counter(cat(r)[8:] for r in S))
  nsS=[r for r in S if cat(r)=='claimed-nosign']
  N=[noticed(r) for r in nsS]
  print(' nosign noticed',collections.Counter(n[1] if n else 'no trace' for n in N))
  for L in (5,15,30):
    later=[(n[0]-r['claim'])/60-L for r,n in zip(nsS,N) if n and (n[0]-r['claim'])/60>L]
    print(' L',L,'noticed later',len(later),'median lead',round(statistics.median(later)) if later else None,'never noticed',sum(n is None for n in N),'noticed within',len(N)-len(later)-sum(n is None for n in N))
P=pickle
