import sys,os,re,glob
sys.path[:0]=["wt/tools/pr","wt/tools/audit/classes"]
import ci_predict as c, ratchet
cl=ratchet.load()
for k in cl:
    s=set()
    for l in open(f"reads/{k}.wt"):
        l=l.strip()
        if l.startswith("R ") and "__pycache__/" in l:
            s.add(re.sub(r"__pycache__/([^/.]+)\.cpython.*",r"\1.py",l[2:]))
    print(k,len(s),"UNSELECTED",sorted(p for p in s if k not in c.class_ratchet_select(cl,{p})))
