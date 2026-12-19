import json,re,sys,os
WT=sys.argv[1]; U=json.load(open(sys.argv[2])); files=[l.strip() for l in open(sys.argv[3])]
mods={}
for f in files:
    if f.endswith((".py",".mjs",".js")):
        b=os.path.basename(f).rsplit(".",1)[0]
        mods.setdefault(b,[]).append(f)
cache={}
def defs(path):
    if path in cache: return cache[path]
    try: t=open(os.path.join(WT,path),encoding="utf-8").read()
    except Exception: t=""
    cache[path]=t; return t
out={}
pat=re.compile(r'\b_?([a-z][a-z0-9_]+)\.([A-Za-z_][A-Za-z0-9_]{2,})\b')
for u in U:
    for m in pat.finditer(u["text"]):
        mod,name=m.group(1),m.group(2)
        if mod.startswith("_"): mod=mod[1:]
        if mod not in mods or name in ("py","md","json","mjs","js","sh","txt","yaml","yml","tsv"): continue
        ok=False
        for p in mods[mod]:
            t=defs(p)
            if re.search(r'(def|class)\s+'+re.escape(name)+r'\b|^\s*'+re.escape(name)+r'\s*[:=]|\b'+re.escape(name)+r'\s*[:=(]|function\s+'+re.escape(name)+r'\b|\b'+re.escape(name)+r'\b',t,re.M):
                ok=True;break
        if not ok: out.setdefault(u["id"],[]).append(f"{mod}.{name}")
json.dump(out,open(sys.argv[4],"w"),indent=1); print(len(out))
for k,v in out.items(): print(k,v)
