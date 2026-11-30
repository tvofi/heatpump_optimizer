import ast,sys
p=open(sys.argv[1]).read(); fm=open(sys.argv[2]).read(); fh=open(sys.argv[3]).read()
pt=ast.parse(p); hd={ast.dump(n) for n in ast.parse(fh).body}
n=miss=still=0
for s in pt.body:
    if isinstance(s,(ast.Import,ast.ImportFrom)): continue
    if isinstance(s,ast.Expr) and isinstance(getattr(s,'value',None),ast.Constant): continue
    n+=1
    seg=ast.get_source_segment(p,s)
    if seg not in fm: miss+=1; print("NOT VERBATIM at merge base:", seg.splitlines()[0])
    if ast.dump(s) in hd: still+=1; print("STILL IN features.py at head:", seg.splitlines()[0])
print(f"statements={n} not_verbatim={miss} still_bound={still}")
