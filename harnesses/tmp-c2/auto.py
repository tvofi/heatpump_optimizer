import sys, json, re, subprocess, os
WT=sys.argv[1]; units=json.load(open(sys.argv[2]))
files=subprocess.run(["git","-C",WT,"ls-files"],capture_output=True,text=True).stdout.split("\n")
fileset=set(files); dirs=set()
for f in files:
    p=f
    while "/" in p:
        p=p.rsplit("/",1)[0]; dirs.add(p)
toks=set(json.load(open(sys.argv[3])))
if 0:
  pass
def sents(t):
    t=re.sub(r"^\s*(#:?|//|/\*+|\*/?)\s?","",t,flags=re.M)
    t=" ".join(t.split())
    return [s for s in re.split(r"(?<=[.!?;])\s+(?=[A-Z`(\"'])",t) if s]
res=[]
for u in units:
    t=u["text"]; probs=[]
    for s in sents(t):
        n=len(s.split())
        if n>40: probs.append(f"C5len{n}")
    cands=set(re.findall(r"``([^`]+)``",t))|set(re.findall(r"(?<!`)`([^`]+)`(?!`)",t))
    cands|=set(re.findall(r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b",t))
    cands|=set(re.findall(r"\b[\w\-]+(?:/[\w\-.]+)+\b",t))
    for c in cands:
        c=c.strip()
        if "/" in c and re.fullmatch(r"[\w\-./]+",c) and not c.startswith("http"):
            cc=c.strip("./").rstrip("/")
            if cc in fileset or cc in dirs or any(f.endswith("/"+cc) or f==cc for f in files): continue
            if re.fullmatch(r"[\w\-]+/[\w\-]+",cc) and not "." in cc:
                # maybe slash-word like on/off
                if not any(cc in f for f in files): probs.append("path?:"+c)
                continue
            probs.append("path?:"+c); continue
        ids=re.findall(r"[A-Za-z_][A-Za-z0-9_]*",c)
        for i in ids:
            if len(i)>2 and "_" in i and i not in toks: probs.append("id?:"+i)
            elif len(i)>3 and i not in toks and c==i and re.search(r"[A-Z].*[a-z]|[a-z][A-Z]",i): probs.append("id?:"+i)
    if probs: res.append((u["id"],u["line"],probs))
for r in res: print(r[0],r[1]," ".join(sorted(set(r[2]))),sep="\t")
