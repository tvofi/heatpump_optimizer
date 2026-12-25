"""decide.py: one row per REMOVE, MERGE, UNPROVEN and argued KEEP of the seven parts, with the judge's verdict"""
from digest import *
import keeps, re, json
H=os.environ["HOME"]
mv=lambda r:r["verdict"].split()[0]
def rid(a,r):
    return {"a1":lambda:"n"+r["n"],"a2":lambda:"r%d"%A["a2"].index(r),"a3":lambda:r["id"],"a4":lambda:"r%d"%A["a4"].index(r),"a5":lambda:r["id"],"a6":lambda:r["id"],"a7":lambda:"n"+r["n"]}[a]()
def key(a,r): return {"a1":lambda:r["mechanism"],"a2":lambda:r["general_rule"][:60],"a3":lambda:r["group"],"a4":lambda:r["file:line"].split(":")[0]+":"+r["in"],"a5":lambda:r["mechanism"],"a6":lambda:r["group"],"a7":lambda:r["group"]}[a]()
def fl(a,r): return {"a4":lambda:r["file:line"],"a6":lambda:r["where"],"a7":lambda:r["place"]}.get(a,lambda:r["file"]+":"+r["line"])()
def rule(a,r): return (r.get("general_rule") or r.get("simplest_general_rule") or r.get("effect_or_general_rule") or "").replace("\t"," ").replace("\n"," ")[:220]
# (part, key-regex, [their verdict]) -> verdict, reason, evidence, group
OV=json.load(open(H+"/ov.json"))
def judge(a,k,item,v,r):
    for o in OV:
        if o["part"]==a and re.search(o["key"],k) and (not o.get("item") or re.search(o["item"],item)) and (not o.get("was") or o["was"]==v) and not (v=="KEEP" and not o.get("was") and str(o.get("v","MERGE")).startswith(("MERGE","REMOVE","UNPROVEN","E-LIST"))): return o
    return None
if __name__=="__main__":
    kk={(x[0],x[1] if not isinstance(x[1],tuple) else x[1]):x for x in keeps.out}
    out=[];miss=collections.Counter()
    for a in A:
        for r in A[a]:
            v=mv(r); k=key(a,r); item=(r.get("item") or r.get("name") or r.get("text") or "")
            if a=="a4": item=r["in"]+" "+r["text"]
            if a=="a6": item=r["name"]
            if v in("OUT","NOT-SPECIAL"): continue
            o=judge(a,k,r["id"] if a in("a5","a6") else item,v,r) or judge(a,k,item,v,r)
            if v=="KEEP":
                kid={"a1":k,"a2":(r["file"],r["item"].split()[0]) if a=="a2" else 0,"a3":k,"a4":k,"a5":k,"a6":r["where"].split(":")[0]+":"+r["name"].split(".")[-1]+"/"+r["where"] if a=="a6" else 0}.get(a)
                text=a=="a5" and r["bar"].startswith("a wrong or missing figure") or a=="a6" and r["where"].startswith("topology.py")
                if text and not o: o={"v":"LISTED","why":"a figure or a text shown to the user; not named by the bar, not removed on that ground","ev":"part's own reading"}
                if not o and (a,kid) not in kk: continue
            if not o: miss[a,k,v]+=1
            j=(o or {}).get("v",v); out.append([a,rid(a,r),k,fl(a,r),item.split("\n")[0][:90].replace("\t"," "),v,j,(o or {}).get("why","") or ("argued from code; read again, the loss without it is a named one: "+(r.get("without_it") or r.get("what_happens_without") or r.get("effect") or "")[:120].replace("\t"," ").replace("\n"," ") if v=="KEEP" else rule(a,r)),(o or {}).get("ev","read" if v=="KEEP" else "the part's own evidence"),(o or {}).get("g","")])
    w=open(H+"/out/decisions.tsv","w"); w.write("part\trow\tmechanism\tfile\titem\ttheir_verdict\tjudge\treason\tevidence\tgroup\n")
    for x in out: w.write("\t".join(map(str,x))+"\n")
    c=collections.Counter((x[0],x[5],x[6]) for x in out)
    for k,n in sorted(c.items()): print(k,n)
    print("unruled",len(miss)); [print("  ",k,n) for k,n in miss.items() if k[2]!="KEEP"]
