import sys, io, tokenize, subprocess, ast
def toks(src):
    out=[]
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT): continue
        out.append((t.type,t.string))
    return out
def nodoc(src):
    tree=ast.parse(src)
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef,ast.Module)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(getattr(n.body[0],'value',None),ast.Constant) and isinstance(n.body[0].value.value,str):
            n.body[0].value.value=""
    return ast.dump(tree)
for f in sys.argv[3:]:
    a=subprocess.check_output(["git","show",f"{sys.argv[1]}:{f}"],text=True)
    b=subprocess.check_output(["git","show",f"{sys.argv[2]}:{f}"],text=True)
    print(f, "tokens(excl comments) equal:", toks(a)==toks(b), "| AST(docstrings blanked) equal:", nodoc(a)==nodoc(b))
