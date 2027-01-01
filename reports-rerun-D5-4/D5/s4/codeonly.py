"""Code of a file with every comment and docstring blanked (line numbers kept)."""
import ast,io,tokenize,sys,functools
def py(src):
    lines=src.splitlines(keepends=True); buf=[list(l) for l in lines]
    def blank(a,b,c,d):
        for r in range(a,c+1):
            s=b if r==a else 0; e=d if r==c else len(buf[r-1])
            for k in range(s,e):
                if buf[r-1][k]!='\n': buf[r-1][k]=' '
    ds=set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):
            ds.add(n.body[0].lineno)
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type==tokenize.COMMENT or (t.type==tokenize.STRING and t.start[0] in ds): blank(t.start[0],t.start[1],t.end[0],t.end[1])
    return ''.join(''.join(l) for l in buf)
KW={'return','typeof','case','in','of','delete','void','throw','new','else','do','instanceof','yield','await'}
def js(s):
    out=list(s);i=0;n=len(s);stack=[];last='';word=''   # stack: brace depth markers for template literals
    def blank(a,b):
        for k in range(a,b):
            if out[k]!='\n': out[k]=' '
    comments=[]
    def tmpl(i):
        while i<n:
            if s[i]=='\\': i+=2;continue
            if s[i]=='`': return i+1,False
            if s.startswith('${',i): return i+2,True
            i+=1
        return i,False
    while i<n:
        c=s[i]
        if s.startswith('//',i):
            j=s.find('\n',i); j=n if j<0 else j; comments.append((i,j)); blank(i,j); i=j; continue
        if s.startswith('/*',i):
            j=s.index('*/',i)+2; comments.append((i,j)); blank(i,j); i=j; continue
        if c in '"\'':
            j=i+1
            while s[j]!=c: j+=2 if s[j]=='\\' else 1
            i=j+1; last=c; word=''; continue
        if c=='`':
            i,op=tmpl(i+1); last='`'; word=''
            if op: stack.append(0); last='{'
            continue
        if c=='/' and (last in '(,=:[!&|?{};+-*%<>~^' or word in KW or last==''):
            j=i+1;cl=False
            while True:
                if s[j]=='\\': j+=2;continue
                if s[j]=='[': cl=True
                elif s[j]==']': cl=False
                elif s[j]=='/' and not cl: break
                elif s[j]=='\n': raise SyntaxError(f'regex at {s.count(chr(10),0,i)+1}')
                j+=1
            i=j+1; last='/r'; word=''; continue
        if stack and c=='{': stack[-1]+=1
        if stack and c=='}':
            if stack[-1]==0:
                stack.pop(); i,op=tmpl(i+1); last='`'; word=''
                if op: stack.append(0); last='{'
                continue
            stack[-1]-=1
        if c.isalnum() or c in '_$': word=(word if i and (s[i-1].isalnum() or s[i-1] in '_$') else '')+c; last='a'
        elif not c.isspace(): word=''; last=c
        i+=1
    js.comments=comments
    return ''.join(out)
@functools.lru_cache(None)
def code(path):
    s=open(path,encoding='utf8').read()
    return js(s) if path.endswith(('.js','.mjs')) else py(s)
if __name__=='__main__': sys.stdout.write(code(sys.argv[1]))
