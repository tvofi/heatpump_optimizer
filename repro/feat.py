import sys
R={}
for t in("fix","join"):
    L=open(f"{sys.argv[1]}/feat-{t}.txt").read().split("\n"); R[t]={l for l in L if l[:4] in("  ok","  FA")}
    F=[l for l in L if l.startswith("  FAIL")]; print("==",t,len(L),"ok",sum(l.startswith("  ok") for l in L),"FAIL",len(F)); print(*[l[:230] for l in F[:15]],*[l[:200] for l in L[-14:]],sep="\n")
print("only fix",[x[:200] for x in list(R["fix"]-R["join"])[:8]]); print("only join",[x[:200] for x in list(R["join"]-R["fix"])[:8]])
