import sys, re, subprocess, os, io, tokenize, ast, json
WT=sys.argv[1]
files=subprocess.run(["git","-C",WT,"ls-files"],capture_output=True,text=True).stdout.split("\n")
toks=set()
for f in files:
    p=os.path.join(WT,f)
    if not os.path.isfile(p): continue
    try: s=open(p,errors="ignore").read()
    except Exception: continue
    if f.endswith(".md") or f.endswith(".mdc") or f.endswith(".txt"): continue
    if f.endswith(".py"):
        try:
            tree=ast.parse(s); doc=set()
            for n in ast.walk(tree):
                if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):
                    doc.add((n.body[0].lineno,n.body[0].col_offset))
            out=[]
            for t in tokenize.generate_tokens(io.StringIO(s).readline):
                if t.type==tokenize.COMMENT: continue
                if t.type==tokenize.STRING and t.start in doc: continue
                out.append(t.string)
            s=" ".join(out)
        except Exception: pass
    elif f.endswith((".sh",".yml",".yaml")) or "/" not in f and "." not in f:
        s="\n".join(re.sub(r"(^|\s)#.*","",l) for l in s.split("\n"))
    elif f.endswith((".js",".mjs")):
        s=re.sub(r"/\*.*?\*/","",s,flags=re.S); s="\n".join(re.sub(r"(^|\s)//.*","",l) for l in s.split("\n"))
    toks.update(re.findall(r"[A-Za-z_][A-Za-z0-9_\-]*",s))
json.dump(sorted(toks),open(sys.argv[2],"w"))
print(len(toks))
