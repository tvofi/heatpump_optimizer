import json,re,sys,io,tokenize,ast,os
WT=sys.argv[1]; units=json.load(open(sys.argv[2]))
def code_only(f):
    s=open(os.path.join(WT,f)).read()
    if f.endswith(".py"):
        out=[]
        try:
            tree=ast.parse(s); doc=set()
            for n in ast.walk(tree):
                if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):
                    doc.add((n.body[0].lineno,n.body[0].col_offset))
            for t in tokenize.generate_tokens(io.StringIO(s).readline):
                if t.type==tokenize.COMMENT or (t.type==tokenize.STRING and t.start in doc): continue
                out.append(t.string)
            return " ".join(out)
        except Exception: return s
    return "\n".join(re.sub(r"(^|\s)#.*","",l) for l in s.split("\n"))
cache={}
for u in units:
    f=u["id"].split("#")[0]
    if not f.startswith("tools/"): continue
    if f not in cache: cache[f]=code_only(f)
    c=cache[f]
    for fl in set(re.findall(r"(?<![\w-])(--[a-z][a-z0-9-]+)",u["text"])):
        if fl not in c:
            print(u["id"],u["line"],fl,sep="\t")
