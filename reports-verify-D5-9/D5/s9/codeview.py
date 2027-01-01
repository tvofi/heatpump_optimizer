"""Code-only view of a file: comments and docstrings blanked, line numbers kept."""
import io,tokenize,ast,re,functools,os
ROOT='.'
def strip_py(src):
    L=src.split('\n'); ls=[list(x) for x in L]
    def blank(a,b):
        (r1,c1),(r2,c2)=a,b
        for r in range(r1,r2+1):
            x=ls[r-1]; s=c1 if r==r1 else 0; e=c2 if r==r2 else len(x)
            for i in range(s,min(e,len(x))): x[i]=' '
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type==tokenize.COMMENT: blank(t.start,t.end)
    for n in ast.walk(ast.parse(src)):
        if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.body:
            d=n.body[0]
            if isinstance(d,ast.Expr) and isinstance(d.value,ast.Constant) and isinstance(d.value.value,str):
                for r in range(d.lineno,d.end_lineno+1): ls[r-1]=[]
    return [''.join(x) for x in ls]
@functools.lru_cache(None)
def view(path):
    src=open(path,encoding='utf-8').read()
    if path.endswith('.py'): return strip_py(src)
    out=[];blk=False
    for l in src.split('\n'):
        s=l.strip()
        if path.endswith(('.js','.mjs')):
            if blk or s.startswith('/*'):
                blk='*/' not in s; out.append(''); continue
            out.append('' if s.startswith('//') else l)
        elif path.endswith(('.sh','.yml','.yaml')): out.append('' if s.startswith('#') else l)
        else: out.append(l)
    return out
norm=lambda s:re.sub(r'\s+','',s)
def holds(a):
    """(ok, why): the literal stands in the code-only text of path[L1..L2]."""
    try: p,l1,l2,t=a; l1=int(l1); l2=int(l2)
    except Exception: return False,'malformed anchor'
    if len(norm(t))<6: return False,'anchor too short'
    if l2-l1>400: return False,'window over 400 lines'
    try: v=view(p)
    except OSError: return False,'no such file'
    return (norm(t) in norm('\n'.join(v[max(0,l1-1):l2])),'not in the code of %s:%d-%d'%(p,l1,l2))
