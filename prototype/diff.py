import json,glob
rows={}
for d in "bghnj":
    for f in sorted(glob.glob(d+"/*.jsonl")):
        for l in open(f):
            r=json.loads(l); k=(r["house"],r["ask"],r["how"]); rows[k]={**rows.get(k,{}),**r}
out=[]
for (h,a,k),b in rows.items():
    if k!="cont+best" or a=="same" or (h,a,"whole") not in rows or (h,"same","cont+best") not in rows: continue
    w,t,n=rows[(h,a,"whole")],rows[(h,"same","today")],rows[(h,"same","cont+best")]
    if "settled" not in w or "settled" not in t or "settled" not in b or "settled" not in n: continue
    q,x=b["settled"]-n["settled"],w["settled"]-t["settled"]; out.append((abs(q-x),h,a,round(q,2),round(x,2)))
out.sort(reverse=True); print("difference: asks",len(out),"kinds",len({o[1] for o in out}),"median",out[len(out)//2][0] if out else None); [print(o) for o in out[:5]]; print("wrong sign over 0.3:",[o for o in out if o[3]*o[4]<0 and min(abs(o[3]),abs(o[4]))>.3])
