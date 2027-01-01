# split units into packets: (file, unit ids) balanced by unit-text + code size
import os,json,re
w=os.path.expanduser('~/work/'); base=w+'base/'
import collections
U=collections.OrderedDict()
for l in open(w+'units.txt',encoding='utf8'):
    i,n,k,t=l.rstrip('\n').split('\t',3); U.setdefault(i.split('#')[0],[]).append((int(n),i,k,t))
pk=[];cur=[];sz=0
def flush():
    global cur,sz
    if cur: pk.append(cur)
    cur=[];sz=0
CAP=130000
for f,us in U.items():
    size=os.path.getsize(base+f)
    if size>CAP*1.15:
        flush(); n=round(size/CAP) or 1; m=len(us)
        for a in range(n):
            s=us[a*m//n:(a+1)*m//n]; cur=[(f,s)]; flush()
    else:
        if sz+size>CAP: flush()
        cur.append((f,us)); sz+=size
flush()
for a,p in enumerate(pk,1):
    with open(f'{w}pk/p{a:02d}.txt','w') as o:
        for f,us in p:
            o.write(f'=== {f}\n')
            for n,i,k,t in us: o.write(f'{i.split("#")[1]}\t{n}\t{k}\t{t[:160]}\n')
    print(a,sum(len(u) for _,u in p),[f'{f.split("/")[-1]}:{u[0][0]}-{u[-1][0]}' for f,u in p][:4],len(p))
