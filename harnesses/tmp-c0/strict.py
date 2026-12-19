import json,re,subprocess,sys,os,tokenize,io
WT=sys.argv[1]
U=json.load(open("units.json"))
files=subprocess.check_output(["git","-C",WT,"ls-files"],text=True).split()
W=set()
for f in files:
    if "mutation_ledger" in f or "/rounds/" in f: continue
    p=os.path.join(WT,f)
    if f.endswith(".py"):
        try:
            src=open(p,encoding="utf-8").read()
            for tok in tokenize.generate_tokens(io.StringIO(src).readline):
                if tok.type==tokenize.NAME: W.add(tok.string)
                elif tok.type==tokenize.STRING and not tok.string.startswith(('"""',"'''")): W.update(re.findall(r"\w+",tok.string))
        except Exception: pass
    elif f.endswith((".js",".mjs",".json",".yaml",".yml",".sh",".toml",".cfg",".ini")):
        try: W.update(re.findall(r"\w+",open(p,encoding="utf-8",errors="ignore").read()))
        except Exception: pass
for uid,f,line,kind,t in U:
    toks=set(re.findall(r'`+([^`\n]+?)`+',t))
    bad=[]
    for tk in toks:
        tk=tk.strip().rstrip("()")
        if not re.match(r'^[A-Za-z_][\w.:]*$',tk): continue
        parts=[p for p in re.split(r'[.:]',tk) if p]
        for p in parts:
            if p in ("py","md","js","json","func","meth","class","data","attr","mod"): continue
            if re.match(r'^[A-Za-z_]\w*$',p) and p not in W: bad.append(tk); break
    if bad: print(uid.split("/")[-1],line,sorted(set(bad)),sep="\t")
print("---- bare")
for uid,f,line,kind,t in U:
    bad=set()
    for tk in re.findall(r'(?<![\w`/.-])([A-Za-z_][A-Za-z0-9]*_[A-Za-z0-9_]+(?:\.[A-Za-z_]\w*)*)',t):
        for p in tk.split("."):
            if "_" in p and p not in W and not p.isupper(): bad.add(tk)
            elif p.isupper() and "_" in p and p not in W: bad.add(tk)
    if bad: print(uid.split("/")[-1],line,sorted(bad),sep="\t")
