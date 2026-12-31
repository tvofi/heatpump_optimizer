import os,sys
os.environ["NS"]="3"
src=open("SCRATCH/d/harness/replay_v.py").read().split('for lab, S in (("pull request"')[0]
sys.argv=["x","--repo","SCRATCH/w","--data","SCRATCH/ten","--only-tried","--blocks","blocks-proven.json","--both","1.08"]
exec(src)
M=P1+("measure","cut"); H=M+("onepass",)
def v(*a): V.clear(); V.update(a)
print("run event scope | seen | design p1-3 | with closing job, queue, one pass, long section uncut | longest queue on the deciding path now")
D=collections.defaultdict(list)
for x in sorted(rows,key=lambda x:(x["event"],x["day"])):
    v(); a=end_of(x,(),3); b=end_of(x,M,3); v("notcut","same","close","queue"); c=end_of(x,H,3); v()
    print(x["id"],x["event"],x["scope"],x["concl"],"%.1f (gate %.1f) | %.1f | %.1f | %.1f"%(a,x["total"]/60,b,c,sum(k[2] for k in x["chain"])/60), "last:",x["chain"][-3][0] if len(x["chain"])>2 else "")
    D[x["event"]].append((a,b,c))
import statistics as st
for e,L in D.items(): m=[st.median(z[i] for z in L) for i in range(3)]; print(e,len(L),"medians %.1f %.1f %.1f"%tuple(m),"less %.0f %% %.0f %%"%(100-100*m[1]/m[0],100-100*m[2]/m[0]))
