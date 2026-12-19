import sys, re, subprocess, json, os
SP=sys.argv[1]
units=json.load(open(f'{SP}/c1work/units.json'))
files=subprocess.check_output(['git','ls-files'],text=True).split()
fileset=set(files)
words=set()
for f in files:
    if f.endswith(('.py','.js','.mjs','.json','.yaml','.sh','.md','.txt','.html')):
        try: src=open(f,encoding='utf-8').read()
        except Exception: continue
        if f.endswith('.py'):
            import ast,tokenize,io
            try:
                tree=ast.parse(src); docs=set()
                for n in ast.walk(tree):
                    if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):
                        docs.add(n.body[0].value.lineno)
                for t in tokenize.generate_tokens(io.StringIO(src).readline):
                    if t.type==tokenize.NAME: words.add(t.string)
                    elif t.type==tokenize.STRING and t.start[0] not in docs: words.update(re.findall(r'[A-Za-z_][A-Za-z0-9_]*',t.string))
            except Exception: words.update(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', src))
        elif f.endswith(('.md','.txt')): continue
        elif f.endswith(('.js','.mjs','.sh')):
            src=re.sub(r'/\*.*?\*/','',src,flags=re.S); src=re.sub(r'(?m)^\s*(//|#).*$','',src)
            words.update(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', src))
        else: words.update(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', src))
# words from code only (non-comment) in production
out=open(f'{SP}/c1work/c2.tsv','w')
for uid,line,kind,text in units:
    cands=set()
    for m in re.findall(r'``([^`]+)``|:\w+:`~?([^`]+)`|(?<!`)`([^`]+)`(?!`)', text):
        for g in m:
            if g: cands.add(g)
    # snake identifiers outside backticks
    for w in re.findall(r'\b[a-z][a-z0-9]*_[a-z0-9_]+\b', text): cands.add(w)
    for c in cands:
        # file paths
        for p in re.findall(r'[\w./-]+\.(?:py|js|mjs|json|md|sh|yaml|txt)\b', c):
            if p not in fileset and not any(f.endswith('/'+p) or f.endswith(p) for f in files):
                out.write(f'{uid}\t{line}\tPATH\t{p}\n')
        for tok in re.findall(r'[A-Za-z_][A-Za-z0-9_]*', c):
            if '_' in tok or re.search(r'[a-z][A-Z]',tok) or (c.strip()==tok and len(tok)>3):
                if tok not in words:
                    out.write(f'{uid}\t{line}\tIDENT\t{tok}\t{c}\n')
