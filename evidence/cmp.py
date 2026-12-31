import json,os
H=os.environ["HOME"]+"/run/"; L=lambda n:{r["job"]:r for r in map(json.loads,open(H+n+".jsonl"))}
h,m,v=L("head"),L("main"),L("rel")
def f(r):
    if not r: return "not run"
    xs=[x for x in (r["out"],r["out"].get("cold_rerun"),(r["out"].get("twin") or {}).get("twin_res")) if x]
    return f"{max([0]+[s for x in xs for s in x['solve_s']]):.0f} / {max(c[0] for x in xs for c in x['cycles']):.0f}"+("" if all(x["status"]=="optimal" for x in xs) else " no plan")
print("| house | e8abc421c1 | main | v11.3.5 |\n|---|---|---|---|")
for j in m: print(f"| {j} | {f(h[j])} | {f(m[j])} | {f(v.get(j))} |")
t=lambda p:sum(r["cpu"] for j,r in h.items() if j.startswith(p))
print("cpu s: houses %.0f curated %.0f combi24 %.0f combi4942 %.0f cooling %.0f all %.0f"%(t("house"),t("cur"),t("combi24"),t("combi4942"),t("cooling"),t("")))
print("cpu of the compared houses: head %.0f main %.0f rel %.0f"%tuple(sum(d[j]["cpu"] for j in m if j in v and j not in("house:030","house:072")) for d in (h,m,v)))
S=[(s,j) for j,r in h.items() if j[:3] in("hou","cur") for x in (r["out"],r["out"].get("cold_rerun"),(r["out"].get("twin") or {}).get("twin_res")) if x for s in x["solve_s"]]
S.sort(); print("solves",len(S),"median",S[len(S)//2][0],"max",S[-1],"over 30 s",len({j for s,j in S if s>30}))
bad=[(j,n,x["status"],x["cycles"],x["over_max"],x["over_cap"],x["finite"]) for j,r in h.items() if j[:3] in("hou","cur") for n,x in (("main",r["out"]),("cold",r["out"].get("cold_rerun")),("twin",(r["out"].get("twin") or {}).get("twin_res"))) if x and (x["status"]!="optimal" or len(x["cycles"])!=3 or min(c[1] for c in x["cycles"])<1 or not x["finite"] or (x["over_max"] or 0)>1e-6 or (x["over_cap"] or 0)>1e-6)]
print("head faults",bad,"form errors",[j for j,r in h.items() if r["out"].get("form_errors")]) if True else 0
