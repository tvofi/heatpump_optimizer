"""a STORED map: rows a merge would have to change (every 8th of the last 200 merges), and the run time of one check"""
import sys,os,time,json
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import docmap as M
def rows(rev):
    v=M.vocab(rev); o={}
    for p,s,a in M.docs(rev):
        for k,i,l,t in M.parts(s,p): o[p,t]=(a,frozenset(x[:1]+x[2:] for x in M.mapping(k,i,t,v)[1]))
    return o
def one(a):
    M.REPO,c=a; A,B=rows(c+"^1"),rows(c); t=time.time(); return c[:10],len(A.keys()^B.keys()),sum(A[k]!=B[k] for k in A.keys()&B.keys()),sum(len(x[1]) for x in B.values()),len(B)
if __name__=="__main__":
    M.REPO=os.path.abspath(sys.argv[1]); ms=[m[0] for m in M.merges(200)][::8]
    with ProcessPoolExecutor(4) as ex: L=list(ex.map(one,[(M.REPO,c) for c in ms]))
    a=sorted(l[1] for l in L); b=sorted(l[2] for l in L); ch=sum(l[1]+l[2]>0 for l in L)
    print(len(L),"merges; change the stored map",ch,"; rows new/gone median",a[len(a)//2],"max",a[-1],"; tags of a standing row change median",b[len(b)//2],"max",b[-1],"; rows",L[0][4],"links",L[0][3])
    t=time.time(); c=time.process_time(); M.fire(ms[0]+"^1",ms[0]); print("one check, cold: wall %.1f s cpu %.1f s"%(time.time()-t,time.process_time()-c))
