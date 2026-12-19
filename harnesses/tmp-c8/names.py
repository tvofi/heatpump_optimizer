import sys, json, re, tokenize, io, glob
us=json.load(open(sys.argv[1]))
toks=set(); strs=set()
for f in glob.glob("custom_components/heatpump_optimizer/**/*.py", recursive=True)+glob.glob("tests/**/*.py",recursive=True):
    try:
        for t in tokenize.generate_tokens(io.StringIO(open(f).read()).readline):
            if t.type==tokenize.NAME: toks.add(t.string)
            elif t.type==tokenize.STRING:
                for w in re.findall(r"[A-Za-z_][\w]*", t.string): strs.add(w)
    except Exception as e: pass
for f in glob.glob("custom_components/heatpump_optimizer/**/*.json",recursive=True)+glob.glob("custom_components/heatpump_optimizer/**/*.js",recursive=True)+glob.glob("custom_components/heatpump_optimizer/**/*.yaml",recursive=True):
    for w in re.findall(r"[A-Za-z_][\w]*", open(f,errors="ignore").read()): strs.add(w)
out=[]
for uid,line,kind,txt in us:
    ids={a or b for a,b in re.findall(r"``([^`]+)``|`([^`]+)`", txt)}
    ids|=set(re.findall(r":(?:func|meth|class|attr|data|mod):`~?([^`]+)`", txt))
    for i in ids:
        i=i.strip().rstrip("()")
        if not re.fullmatch(r"[A-Za-z_][\w.]*", i): continue
        for seg in i.split("."):
            if seg not in toks and seg not in strs:
                out.append((line,uid.split("#")[1],i,seg))
for o in sorted(out): print(*o)
