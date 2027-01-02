import json,collections,sys
R={}
for f in sys.argv[1:]:
    for l in open(f):
        r=json.loads(l); R[r['var'],r['label'],r['house'],r['day'],r['nudge']]=r
for v in sorted({k[0] for k in R}):
  for arm in ('band','cap'):
    ks=[k for k in R if k[0]==v and k[1]==arm and (v,'base',*k[2:]) in R]
    if not ks: continue
    B=[R[(v,'base',*k[2:])] for k in ks]; S=[R[k] for k in ks]; n=len(ks)
    d=[s['room']-b['room'] for s,b in zip(S,B)]
    nul=[abs(R[(v,'base',k[2],k[3],1)]['room']-R[(v,'base',k[2],k[3],0)]['room']) for k in ks if (v,'base',k[2],k[3],1) in R and (v,'base',k[2],k[3],0) in R]
    print(f"{v:28s} {arm}: {n} cells, same {sum(b['hash']==s['hash'] for b,s in zip(B,S))}, room {sum(d)/n:+.3f} ({min(d):+.2f}..{max(d):+.2f}), |d|>.05 {sum(abs(x)>.05 for x in d)}, paid {sum(s['paid'] for s in S)/sum(b['paid'] for b in B)*100-100:+.1f}%, under {sum(s['under']-b['under'] for s,b in zip(S,B)):+.2f}"+(f", null room max {max(nul):.3f}" if nul else ''))
