import ast,sys
P=open(sys.argv[1]).read(); B=open(sys.argv[2]).read(); H=open(sys.argv[3]).read()
t=ast.parse(P); lines=P.splitlines(keepends=True)
miss=[];n=0;still=[]
bt={ast.dump(x) for x in ast.parse(H).body if not isinstance(x,(ast.Import,ast.ImportFrom))}
for s in t.body:
    if isinstance(s,(ast.Import,ast.ImportFrom)): continue
    n+=1; txt="".join(lines[s.lineno-1:s.end_lineno])
    if txt not in B: miss.append(s.lineno)
    if ast.dump(s) in bt: still.append(s.lineno)
print(f"plants non-import statements: {n}; not verbatim in base features.py: {miss}; still duplicated in head features.py: {still}")
