import json,re,sys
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
    # usage: python3 c5len_file.py <path relative to root> [root=.] [wt=. for text_ledger]
    import os
    path=sys.argv[1]; root=sys.argv[2] if len(sys.argv)>2 else "."
    wt=os.environ.get("WT",".")
    sys.path.insert(0, os.path.join(wt,"tools/audit"))
    import text_ledger as tl
    units=tl.units_of(path, open(os.path.join(root,path),encoding="utf-8").read(), "D5")
    n=sum(1 for uid,line,kind,t in units if longs(t,kind))
    if os.environ.get("LIST"):
        for uid,line,kind,t in units:
            if longs(t,kind): print(uid,line)
    print(n)
