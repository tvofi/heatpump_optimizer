import json, re, sys, textwrap, os
sys.path.insert(0, os.path.join(os.getcwd(), "tools/audit")) if os.path.isdir("tools/audit") else sys.path.insert(0, "wt/tools/audit")
import text_ledger as tl
def clean(kind, t):
    if kind=="comment":
        lines=[re.sub(r"^\s*(#+:?|//+) ?","",l) for l in t.splitlines()]
    else:
        first,*rest=t.splitlines() or [""]
        lines=[first]+textwrap.dedent("\n".join(rest)).splitlines()
    return lines
def long_sentences(kind, t):
    lines=clean(kind,t)
    paras=[];cur=[]
    for l in lines:
        s=l.rstrip()
        if not s.strip() or re.match(r"^\s{4,}\S",s) or "===" in s or s.lstrip().startswith(("|","$ ","python","PYTHONPATH","node ")) or re.match(r"^-{3,}",s.strip()):
            if cur: paras.append(" ".join(cur)); cur=[]
            continue
        if re.match(r"^\s*([*-]|\d+[.)])\s",s):
            if cur: paras.append(" ".join(cur)); cur=[]
            s=re.sub(r"^\s*([*-]|\d+[.)])\s","",s)
        cur.append(s.strip())
    if cur: paras.append(" ".join(cur))
    out=[]
    for p in paras:
        for sen in tl.sentences(p):
            n=len(sen.split())
            if n>40: out.append((n,sen))
    return out
if __name__=="__main__":
    U=json.load(open("tmp-c6/units.json"))
    res={}
    for u in U:
        ls=long_sentences(u["kind"],u["text"])
        if ls: res[u["id"]]=[(n,s[:120]) for n,s in ls]
    json.dump(res,open("tmp-c6/c5.json","w"),indent=1)
    from collections import Counter
    c=Counter(k.split("#")[0] for k in res)
    print(len(res), sum(len(v) for v in res.values())); print(c.most_common())
