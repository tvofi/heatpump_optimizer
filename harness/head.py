import os,sys
os.environ["NS"]="3"
src=open("SCRATCH/d/harness/replay_v.py").read().split('for lab, S in (("pull request"')[0]
sys.argv=["x","--repo","SCRATCH/w","--only-tried","--blocks","blocks-proven.json","--both","1.08"]
exec(src.replace('__file__','"SCRATCH/d/harness/replay_v.py"'))
import statistics as st
M=P1+("measure","cut"); H=M+("onepass",)
for e in("pull_request","push"):
    X=[x for x in rows if x["event"]==e]
    v0=[end_of(x,(),3) for x in X]; V.clear(); a=[end_of(x,M,3) for x in X]; V.update(("notcut","same","close","queue")); b=[end_of(x,H,3) for x in X]; V.clear()
    for n,z in(("design",a),("harder",b)):
        r=sorted(100*(1-p/q0) for p,q0 in zip(z,v0)); print(e,n,"per-head saving p20 %.0f p50 %.0f p80 %.0f; heads saving >=30 %%: %.0f %%; slower than now: %.0f %%"%(r[len(r)//5],st.median(r),r[len(r)*4//5],100*sum(x>=30 for x in r)/len(r),100*sum(x<-.5 for x in r)/len(r)))
    for c in("success","failure"):
        I=[i for i,x in enumerate(X) if x["concl"]==c]; print("  ",c,len(I),"now %.1f design %.1f harder %.1f"%tuple(st.median(z[i] for i in I) for z in(v0,a,b)))
