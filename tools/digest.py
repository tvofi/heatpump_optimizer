import csv,sys,os,collections,re
csv.field_size_limit(10**9); H=os.environ["HOME"]+"/aud/"
def rd(a,f="table.tsv"): return list(csv.DictReader(open(H+a+"/"+f),delimiter="\t",quoting=csv.QUOTE_NONE))
A={f"a{i}":rd(f"a{i}") for i in range(1,8)}
if __name__=="__main__":
    for a,rs in A.items():
        c=collections.Counter(r["verdict"].split()[0] if r["verdict"] else "?" for r in rs); print(a,len(rs),dict(c)); print("   cols",list(rs[0]))
        gk={"a1":"mechanism","a3":"group","a5":"mechanism","a6":"group","a7":"group"}.get(a)
        if gk: print("   groups with REMOVE/MERGE:",len({r[gk] for r in rs if r["verdict"].startswith(("REMOVE","MERGE"))}))
    m=rd("a5","mechanisms.tsv"); print("a5 mech cols",list(m[0]),len(m))
