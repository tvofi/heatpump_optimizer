import sys, numpy as np
def load(f):
    d={}
    for l in open(f):
        p=l.split(); d[p[1]]=dict(x.split("=") for x in p[2:])
    return d
a,b=load(sys.argv[1]),load(sys.argv[2])
rows=[]
for c in sorted(a):
    ja,jb=float(a[c]['J']),float(b[c]['J'])
    rows.append((c,100*(ja-jb)/abs(ja),ja-jb,a[c],b[c]))
for r in sorted(rows,key=lambda r:-abs(r[1])):
    if abs(r[1])>1e-4: print(f"{r[0]:48s} {r[1]:+.3f}% dJ={r[2]:+.4f} J={r[3]['J']} bill {r[3]['bill']}->{r[4]['bill']} room {r[3]['room_min']}->{r[4]['room_min']} dhwbr {r[3]['dhw_breach']}->{r[4]['dhw_breach']} ncand {r[3]['ncand']}->{r[4]['ncand']} step0 {r[3]['step0']}->{r[4]['step0']}")
nf=np.array([r[1] for r in rows if '/flat/' not in r[0]]); fl=np.array([r[1] for r in rows if '/flat/' in r[0]])
print(f"RESULT nonflat n={nf.size} better={(nf>1e-4).sum()} worse={(nf<-1e-4).sum()} mean={nf.mean():.4f}%  flat n={fl.size} better={(fl>1e-4).sum()} worse={(fl<-1e-4).sum()} mean={fl.mean():.4f}%")
