import json,re,subprocess,sys
WT=sys.argv[1]
U=json.load(open(sys.argv[2]))
def clean(t,kind):
    if kind=="comment":
        t="\n".join(re.sub(r'^\s*#+ ?','',l) for l in t.splitlines())
    return t
files=subprocess.check_output(["git","-C",WT,"ls-files"],text=True).split()
fileset=set(files)
alltext={}
cache={}
import os
WORDS=set()
for f in files:
    if "mutation_ledger" in f: continue
    try: WORDS.update(re.findall(r"\w+",open(os.path.join(WT,f),encoding="utf-8",errors="ignore").read()))
    except Exception: pass
def exists(tok):
    return tok in WORDS
out=open(sys.argv[3],"w")
for uid,f,line,kind,t in U:
    c=clean(t,kind)
    flat=" ".join(c.split())
    # C5
    sents=re.split(r'(?<=[.!?;:])\s+(?=[A-Z`(#*"\'0-9])|\n\s*\n',c)
    longs=[len(s.split()) for s in sents if len(s.split())>40]
    # C2 identifiers in backticks
    toks=set(re.findall(r'`+([^`]+?)`+',c))
    bad=[]
    for tk in toks:
        tk=tk.strip()
        m=re.match(r'^[:\w./-]+$',tk)
        if not m: continue
        base=tk
        # path-like
        if "/" in tk and re.search(r'\.\w+$',tk):
            if tk not in fileset and not any(x.endswith(tk) for x in files): bad.append("PATH:"+tk)
            continue
        parts=[p for p in re.split(r'[.:]',tk) if p and not p.endswith(("py","md","js","json"))]
        last=re.sub(r'\(\)$','',tk).split(".")[-1].split(":")[-1]
        if last and re.match(r'^\w+$',last) and not exists(last): bad.append("ID:"+tk)
    # bare paths
    for p in set(re.findall(r'\b[\w./-]+/[\w.-]+\.(?:py|md|js|mjs|json|sh|yaml|txt)\b',c)):
        if p not in fileset and not any(x.endswith("/"+p) or x==p for x in files): bad.append("BPATH:"+p)
    for p in set(re.findall(r'(?<![\w/])(\w+\.(?:py|md|mjs|js))\b',c)):
        if not any(x.split("/")[-1]==p for x in files): bad.append("FILE:"+p)
    out.write("\t".join([uid,str(line),kind,",".join(map(str,longs)),";".join(sorted(set(bad)))])+"\n")
