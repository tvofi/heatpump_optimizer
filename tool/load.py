"""write-time load: new or changed parts per merge; and how many of the finders' false sentences those merges wrote"""
import json,sys,os,collections,re,subprocess
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import docmap as M
def one(a):
    repo,c=a; M.REPO=repo; A,B=M.tree(c+"^1"),M.tree(c); n=collections.Counter(); w=collections.Counter()
    for p in B:
        u=M.audience(p)
        if u and A.get(p)!=B[p]:
            old={x[3] for x in M.parts(A[p],p)} if p in A else set()
            for x in M.parts(B[p],p):
                if x[3] not in old: n[u]+=1; w[u]+=len(x[3].split())
    return c,dict(n),dict(w)
if __name__=="__main__":
    repo=os.path.abspath(sys.argv[1]); M.REPO=repo; N=200; ms=[m[0] for m in M.merges(N)]
    with ProcessPoolExecutor(4) as ex: L=list(ex.map(one,[(repo,c) for c in ms],chunksize=10))
    for u in("user","dev"):
        x=sorted(l[1][u] for l in L if u in l[1]); y=sum(l[2].get(u,0) for l in L)
        print(u,"merges that write",len(x),"parts new or changed: median",x[len(x)//2],"p90",x[int(.9*len(x))],"max",x[-1],"sum",sum(x),"words",y)
    win={c[:40] for c in ms}; fr=json.load(open(os.path.expanduser("~/probe/sample_raw.json.frame"))); sys.path.insert(0,repo+"/tools/audit"); import text_ledger,tempfile
    base="9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; got=collections.Counter(); tot=collections.Counter(); bl={}; 
    for k,v in fr.items():
        seen=set()
        for s in v:
            if s["unit"] in seen: continue
            seen.add(s["unit"]); p=s["unit"].split("#")[0]
            if p not in bl:
                try: src=M.git("show",base+":"+p)
                except Exception: bl[p]=({},[]); continue
                u={}
                for dim in("D5","D6"):
                    try:
                        for uid,line,kind,t in text_ledger.units_of(p,src,dim): u[uid]=line
                    except Exception as e: pass
                    try:
                        d=tempfile.mkdtemp(); os.makedirs(os.path.dirname(d+"/"+p) or d,exist_ok=True); open(d+"/"+p,"w").write(src)
                        for uid,line,kind,t in text_ledger.enumerate_units(d,[p],dim): u[uid]=line
                    except Exception as e: pass
                bl[p]=(u,[l.split()[0].lstrip("^") for l in M.git("blame","--first-parent","-l","-s",base,"--",p).splitlines()])
            u,b=bl[p]; ln=u.get(s["unit"]); tot[k]+=1
            if ln and ln<=len(b): got[k]+=b[ln-1][:39] in {c[:39] for c in win}
            else: got[k,"no line"]+=1
    print("false sentences on main's tip, and how many stand on a line last written in the window:",dict(tot),dict(got))
