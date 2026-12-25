#!/usr/bin/env python3
"""census.py <base tree> <head tree>: every def, class, module constant, condition and except handler
ADDED OR CHANGED in part A1's files, by syntax tree. A key is the unparsed node; a key the base package
holds anywhere is `moved`, not added. Prints TSV: file line kind owner status text, then counts on stderr."""
import ast, sys, pathlib, collections
A1 = "optimizer dhw_planner duty_legs price_model tariff grid_fee fd_gradient published_plan plan_breach whatif manual_plan scenario_offer scenario_savings process_worker batchmath".split()
P = "custom_components/heatpump_optimizer"
def strip(n):
    n = ast.parse(ast.unparse(n)).body[0]
    for f in ast.walk(n):
        if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and ast.get_docstring(f) is not None:
            f.body = f.body[1:] or [ast.Pass()]
    return ast.unparse(n)
def items(path):
    t = ast.parse(path.read_text()); out = []
    def conds(e):
        if isinstance(e, ast.BoolOp):
            for v in e.values: yield from conds(v)
        elif isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not): yield from conds(e.operand)
        else: yield e
    def walk(n, owner, top):
        for c in ast.iter_child_nodes(n):
            o = owner
            if isinstance(c,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                o = f"{owner}.{c.name}" if owner else c.name
                out.append((c.lineno, "class" if isinstance(c,ast.ClassDef) else "def", o, strip(c), c.name))
            elif top and isinstance(c,(ast.Assign,ast.AnnAssign)) :
                tg = c.targets if isinstance(c,ast.Assign) else [c.target]
                out.append((c.lineno,"const",owner,ast.unparse(c),",".join(ast.unparse(x) for x in tg)))
            if isinstance(c,(ast.If,ast.IfExp,ast.While,ast.Assert)):
                for e in conds(c.test): out.append((e.lineno,"cond",o,ast.unparse(e),""))
            elif isinstance(c,ast.comprehension):
                for i in c.ifs:
                    for e in conds(i): out.append((e.lineno,"cond",o,ast.unparse(e),""))
            elif isinstance(c,ast.BoolOp) :
                for e in conds(c): out.append((e.lineno,"cond",o,ast.unparse(e),""))
            elif isinstance(c,ast.ExceptHandler):
                out.append((c.lineno,"except",o,ast.unparse(c.type) if c.type else "",""))
            walk(c,o,False)
    walk(t,"",True)
    seen=set(); r=[]
    for i in out:
        k=(i[0],i[1],i[2],i[3])
        if k not in seen: seen.add(k); r.append(i)
    return sorted(r)
base, head = map(pathlib.Path, sys.argv[1:3])
bf = {p.stem: items(p) for p in (base/P).glob("*.py")}
anyw = collections.Counter((k,x) for f in bf.values() for _,k,_,x,_ in f if k!="const")
anyw += collections.Counter(("const",x) for f in bf.values() for _,k,_,x,_ in f if k=="const")
bnames = {(k,n) for f in bf.values() for _,k,_,_,n in f if n}
tot = collections.Counter()
for m in A1:
    p = head/P/f"{m}.py"
    if not p.exists(): continue
    own = collections.Counter((k,x,o if k in("cond","except") else "") for _,k,o,x,_ in bf.get(m,[]))
    for ln,k,o,x,n in items(p):
        key=(k,x,o if k in("cond","except") else "")
        if own[key]>0: own[key]-=1; continue
        if anyw[(k,x)]>0 and k not in("except",): st="moved"
        elif n and (k,n) in bnames: st="changed"
        else: st="added"
        tot[(k,st)]+=1; tot[(m,st)]+=1
        print(f"{m}.py\t{ln}\t{k}\t{o or n}\t{st}\t{' '.join(x.split())[:160] if k!='def' and k!='class' else n}")
for k,v in sorted(tot.items()): print(*k,v,file=sys.stderr)
