# source text with comments (and Python docstrings) blanked to spaces, line numbers kept
import ast,io,tokenize,re
def blank(path,s):
    if path.endswith('.py'):
        L=s.splitlines(True); cut=[]
        try:
            for t in tokenize.generate_tokens(io.StringIO(s).readline):
                if t.type==tokenize.COMMENT: cut.append((t.start,t.end))
            for n in ast.walk(ast.parse(s)):
                if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):
                    e=n.body[0]; r=L[e.lineno-1].encode(); a=len(r[:e.col_offset].decode()); r2=L[e.end_lineno-1].encode(); b=len(r2[:e.end_col_offset].decode())
                    cut.append(((e.lineno,a),(e.end_lineno,b)))
        except (SyntaxError,tokenize.TokenError): return s
        for (l1,c1),(l2,c2) in cut:
            for i in range(l1,l2+1):
                x=L[i-1]; a=c1 if i==l1 else 0; b=c2 if i==l2 else len(x.rstrip('\n'))
                L[i-1]=x[:a]+' '*(b-a)+x[b:]
        return ''.join(L)
    if path.endswith('.sh'):
        return re.sub(r'(?m)^(\s*)#.*$',r'\1',s)
    if path.endswith(('.mjs','.js')):
        s=re.sub(r'(?s)/\*.*?\*/',lambda m:re.sub(r'[^\n]',' ',m[0]),s)
        return re.sub(r'(?m)^(\s*)//.*$',r'\1',s)
    return s
