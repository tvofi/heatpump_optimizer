"""Run the two batch-E pin functions of 277b32a5ae statement by statement on the tree in the current folder; print every
statement that raises and every part of an `and` that is false. usage: pin_pieces.py <file with the two functions>"""
import ast,sys
sys.path[:0]=['tests/hastub','tests','custom_components']
import guard_pins as g
src=open(sys.argv[1]).read(); tree=ast.parse(src)
def parts(e):
    if isinstance(e,ast.BoolOp) and isinstance(e.op,ast.And):
        for v in e.values: yield from parts(v)
    else: yield e
for fn in tree.body:
    ns=dict(vars(g)); print('##',fn.name); n=bad=0
    for st in fn.body:
        if isinstance(st,ast.Return): continue
        if isinstance(st,ast.AnnAssign) and isinstance(st.annotation,ast.Subscript) and st.value is not None and isinstance(st.value,ast.Dict):
            st=ast.Assign([st.target],st.value,lineno=st.lineno,col_offset=0)
        v=getattr(st,'value',None)
        if isinstance(st,ast.Assign) and isinstance(v,ast.BoolOp):
            for p in parts(v):
                n+=1; s=ast.unparse(p)
                try: ok=eval(compile(ast.Expression(p),'p','eval'),ns); extra=''
                except Exception as x: ok=False; extra=f' {type(x).__name__}: {x}'
                if not ok:
                    bad+=1; vals=[]
                    for c in ast.walk(p):
                        if isinstance(c,ast.Compare):
                            for q in (c.left,*c.comparators):
                                try: vals.append(repr(eval(compile(ast.Expression(q),'q','eval'),ns))[:60])
                                except Exception: pass
                    print(f' FALSE L{p.lineno} {s[:170]}{extra} {vals}')
        try: exec(compile(ast.Module([st],[]),'p','exec'),ns)
        except Exception as x: print(f' RAISE L{st.lineno} {ast.unparse(st)[:130]} -> {type(x).__name__}: {str(x)[:150]}')
    print(n,'parts',bad,'false')
