import json,os
from statistics import mean
R={}
for l in open(os.path.expanduser('one_sided_20_cells.jsonl')):
    r=json.loads(l); R[r['label'],r['var'],r['house'],r['day']]=r
C=sorted({k[2:] for k in R}); V=sorted({k[1] for k in R})
for v in V:
    ks=[c for c in C if ('base',v,*c) in R and ('cap',v,*c) in R]
    print(v,len(ks),'same',sum(R['base',v,*c]['hash']==R['cap',v,*c]['hash'] for c in ks))
t={20:(20,20.01,20.02),21:(20.98,20.99,21),22:(22,22.01,22.02),23:(22.98,22.99,23)}
m=lambda a,T,c,f:mean(R[a,f'day {x:.2f}',*c][f] for x in t[T])
for a in('base','cap'):
  for T in(20,22,23):
    d={c:m(a,T,c,'room')-m('base',21,c,'room') for c in C}
    pay=mean(m(a,T,c,'paid')/m('base',21,c,'paid')-1 for c in C)*100
    print(a,T,'mean %+.3f min %+.2f max %+.2f warmer %d cooler %d of %d paid %+.1f%%'%(mean(d.values()),min(d.values()),max(d.values()),sum(x>.05 for x in d.values()),sum(x<-.05 for x in d.values()),len(d),pay),'over %+.3f miss %+.3f'%tuple(sum(m(a,T,c,f)-m('base',21,c,f) for c in C) for f in('over','miss')))
  print({c:[round(m(a,T,c,'room')-m('base',21,c,'room'),2) for T in(20,22,23)] for c in C if c[1]=='cold'})
