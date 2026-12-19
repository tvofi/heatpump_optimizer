import sys,re,json,os,ast,subprocess
SP=sys.argv[1]; PK='custom_components/heatpump_optimizer'
units=json.load(open(f'{SP}/c1work/units.json'))
mods={}
for f in subprocess.check_output(['git','ls-files',PK],text=True).split():
    if f.endswith('.py'):
        m=f[len(PK)+1:-3].replace('/','.')
        src=open(f).read(); names=set()
        try:
            for n in ast.walk(ast.parse(src)):
                if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): names.add(n.name)
                elif isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store): names.add(n.id)
                elif isinstance(n,ast.Attribute) and isinstance(n.ctx,ast.Store): names.add(n.attr)
                elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): names.add(n.target.id)
                elif isinstance(n,(ast.Import,ast.ImportFrom)):
                    for a in n.names: names.add((a.asname or a.name).split('.')[0])
                elif isinstance(n,ast.arg): names.add(n.arg)
        except Exception: pass
        mods[m]=names
alldefs=set().union(*mods.values())
for uid,line,kind,text in units:
    for ref in re.findall(r'``([^`]+)``|:\w+:`~?([^`]+)`', text):
        r=(ref[0] or ref[1]).strip().rstrip('()')
        m=re.fullmatch(r'([a-z_][a-z0-9_]*(?:\.[a-z_][a-z0-9_]*)*)\.([A-Za-z_][A-Za-z0-9_]*)(?:\.[A-Za-z_]\w*)*',r)
        if m and m.group(1) in mods:
            if m.group(2) not in mods[m.group(1)]: print(uid,line,'QUAL',r,sep='\t')
        elif ref[1] and re.fullmatch(r'[A-Za-z_]\w*',r) and r not in alldefs:
            print(uid,line,'ROLE',r,sep='\t')
