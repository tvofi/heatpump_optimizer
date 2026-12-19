import json,re,sys
U=json.load(open(sys.argv[1]))
def paras(t,kind):
    if kind=="comment":
        lines=[re.sub(r'^\s*(#+:?|//+|/\*+|\*+/?|\*)\s?','',x) for x in t.split("\n")]
    else: lines=t.split("\n")
    out=[];cur=[]; incode=False
    for x in lines:
        s=x.strip()
        if s.startswith("```"): incode=not incode; continue
        if incode: continue
        if re.fullmatch(r'[=\-~*_ ]{5,}',s) or (s.startswith('---') and s.rstrip('-').strip()):
            if cur: out.append(" ".join(cur)); cur=[]
            continue
        brk = (not s) or s.startswith(("-","* ","+ ",">>>","$ ")) or re.match(r'^\d+[.)]\s',s) or (cur and re.search(r'[:.!?]$',cur[-1])) or x.startswith("    ")
        if brk and cur: out.append(" ".join(cur)); cur=[]
        if s: cur.append(s)
    if cur: out.append(" ".join(cur))
    return out
def longs(t,kind):
    r=[]
    for p in paras(t,kind):
        for s in re.split(r'(?<=[.!?])\s+(?=[A-Z`(\'"])',p):
            n=len(s.split())
            if n>40: r.append((n,s))
    return r
if __name__=="__main__":
    res={}
    for u in U:
        l=longs(u["text"],u["kind"])
        if l: res[u["id"]]=l
    json.dump(res,open(sys.argv[2],"w"),indent=0)
    print(len(res))
    from collections import Counter
    print(Counter(k.split("#")[0] for k in res))
