import sys, json, re
sys.path.insert(0,"tools/audit"); import text_ledger as t
us=json.load(open(sys.argv[1])); src=open("custom_components/heatpump_optimizer/coordinator.py").read().splitlines()
SENT2=re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[a-z])")
ABBR=re.compile(r"(e\.g|i\.e|vs|etc|cf)\.$")
def sents(text):
    out=[]
    for para in re.split(r"\n\s*\n|\n\s*[*-]\s+|\n\s*\d+\.\s+", text):
        for s in t.sentences(para):
            parts=[]; cur=""
            for p in re.split(r"(?<=[.!?])\s+(?=[a-z])", s):
                cur = (cur+" "+p).strip() if cur else p
                if not ABBR.search(cur.split()[-1] if cur.split() else ""):
                    parts.append(cur); cur=""
            if cur: parts.append(cur)
            out+=parts
    return out
res={}
for uid,line,kind,txt in us:
    if kind=="comment":
        groups=[]; cur=[]
        lines=txt.split("\n")
        for k,l in enumerate(lines):
            srcl=src[line-1+k]
            inline = not srcl.lstrip().startswith("#")
            body=re.sub(r"^\s*#:?\s?","",l)
            if inline:
                if cur: groups.append(" ".join(cur)); cur=[]
                groups.append(body)
            else: cur.append(body)
        if cur: groups.append(" ".join(cur))
        segs=[s for g in groups for s in sents(g)]
    else:
        segs=sents(txt)
    longs=[(len(s.split()),s) for s in segs if len(s.split())>40]
    if longs: res[uid]=(line,longs)
print(len(res))
json.dump(res,open(sys.argv[2],"w"))
for u,(line,l) in sorted(res.items(), key=lambda x:x[1][0]): print(line, [n for n,_ in l])
