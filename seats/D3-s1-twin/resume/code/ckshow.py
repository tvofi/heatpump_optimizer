import json,glob,os,sys
W="@ROOT@/work/"; last={}
for l in open(W+"rows.jsonl"):
    r=json.loads(l)
    if r.get("method")=="plain": last[r["site"],r["script"]]=r
tot=eq=un=0; a=b=0
for f in sorted(glob.glob(W+"jobs/"+(sys.argv+["cmp"])[1]+"-*.jsonl")):
    for l in open(f):
        r=json.loads(l)
        if r["site"].startswith("null"):
            print("NULL",r["script"],r["site"],r["status"],r["check"][:80],r["secs"]); continue
        p=last[r["site"],r["script"]]; tot+=1
        un+=r["status"]=="unreached"
        if r["status"]=="unreached": r["status"]="survived"
        same=p["status"]==r["status"]; eq+=same
        if r["status"] in("killed","survived"): a+=p["secs"]; b+=r.get("secs",0)
        if not same or p["check"]!=r.get("check",""): print("DIFF" if not same else "check",r["script"][6:],r["site"][36:],"|",p["status"],p["check"][:50],"|",r["status"],r.get("check","")[:90],r.get("unit"),p["secs"],r.get("secs"))
print("judged",tot,"(of them never reached",un,") equal",eq,"plain secs",round(a),"fork secs",round(b))
