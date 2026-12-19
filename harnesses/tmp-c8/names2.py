import sys, json, re, tokenize, io, glob
us=json.load(open(sys.argv[1]))
toks=set(); strs=set()
for f in glob.glob("custom_components/heatpump_optimizer/**/*.py", recursive=True)+glob.glob("tests/**/*.py",recursive=True)+glob.glob("tools/**/*.py",recursive=True):
    try:
        for t in tokenize.generate_tokens(io.StringIO(open(f).read()).readline):
            if t.type==tokenize.NAME: toks.add(t.string)
            elif t.type==tokenize.STRING:
                for w in re.findall(r"[A-Za-z_][\w]*", t.string): strs.add(w)
    except Exception: pass
for f in glob.glob("custom_components/heatpump_optimizer/**/*",recursive=True):
    if f.endswith((".json",".js",".yaml",".md")):
        for w in re.findall(r"[A-Za-z_][\w]*", open(f,errors="ignore").read()): strs.add(w)
for uid,line,kind,txt in us:
    for w in set(re.findall(r"(?<![\w.-])(_?[a-z][a-z0-9]*(?:_[a-z0-9]+)+|_[a-z][a-z0-9]+|[A-Z][a-z]+(?:[A-Z][a-z0-9]+)+|[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)(?![\w-])", txt)):
        if w not in toks and w not in strs:
            print(line, uid.split("#")[1], w)
