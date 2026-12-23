"""Reviewer's sweep: over walk, body_names, closure_names, emit_ann_strings and _may_register, drop each statement, each boolean operand, each tuple element and each call's `local`-family argument, one at a time, through r12_counter_self_check()."""
import sys, ast, copy, pathlib, traceback
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import mut
from concurrent.futures import ProcessPoolExecutor
S=mut.SRC; T=ast.parse(S); LN=S.split("\n")
fns=[n for n in ast.walk(T) if isinstance(n,ast.FunctionDef) and n.name in("live_census","_may_register")]
tgt=[]
for f in fns:
    if f.name=="_may_register": tgt.append(f)
    else: tgt+=[n for n in ast.walk(f) if isinstance(n,ast.FunctionDef) and n.name in("walk","body_names","closure_names","emit_ann_strings")]
B=[0]
for l in S.encode().split(b"\n"): B.append(B[-1]+len(l)+1)
SB=S.encode()
def span(n): return B[n.lineno-1]+n.col_offset, B[n.end_lineno-1]+n.end_col_offset
M=[]
def add(k,n,new):
    a,b=span(n); M.append((f"{k} L{n.lineno}:{n.col_offset} {' '.join(ast.unparse(n).split())[:90]}",a,b,new))
for f in tgt:
    for n in ast.walk(f):
        if isinstance(n,ast.stmt) and n is not f and not isinstance(n,(ast.FunctionDef,)):
            if isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant): continue
            add("STMT",n,"pass")
        if isinstance(n,ast.BoolOp):
            for v in n.values: add("BOOL",v,"True" if isinstance(n.op,ast.And) else "False")
        if isinstance(n,(ast.Tuple,ast.List)) and isinstance(n.ctx,ast.Load) and len(n.elts)>1 and n in [x for p in ast.walk(f) for x in ([p.iter] if isinstance(p,(ast.For,ast.comprehension)) else [p.args[1]] if isinstance(p,ast.Call) and getattr(p.func,"id","")=="isinstance" else [c for c in getattr(p,"comparators",[])])]:
            for i,e in enumerate(n.elts):
                m=copy.deepcopy(n); del m.elts[i]; M.append((f"ELT L{e.lineno}:{e.col_offset} {ast.unparse(e)[:80]}",*span(n),ast.unparse(m)))
        if isinstance(n,ast.Call) and getattr(n.func,"id","") in("walk","emit_ann_strings"):
            for e in n.args:
                if isinstance(e,ast.Name) and e.id in("local","body","seen","in_method","in_body","lambda_local"): add("ARG",e,"{}")
                if isinstance(e,ast.Name) and e.id in("inner","ni"): add("ARG",e,"frozenset()")
def one(t):
    n,a,b,new=t
    try:
        m=mut.load((SB[:a]+new.encode()+SB[b:]).decode()); red=[k for k,ok in m.r12_counter_self_check() if not ok]
        return n,"killed" if red else "SURVIVED"
    except Exception as e: return n,"killed-by-error "+type(e).__name__
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex:
        r=list(ex.map(one,M,chunksize=2))
    print(len(r),"mutants",sum(v=="SURVIVED" for _,v in r),"survive")
    for n,v in r: print(f"{v:16} {n}")
