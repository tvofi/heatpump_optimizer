"""v01_bytecode.py: own count for D5-s10-01. Run from the baseline root: python3 $HOME/verify-D5-10/v01_bytecode.py
Metric: R.check names whose literal text the CPython compiler drops from tests/features_model.py's bytecode (it emits no code after an unconditional return).
Perturbation: the two lines of _ct_uncertified moved above the loop -> 0."""
import ast,types
s=open("tests/features_model.py").read()
def consts(c,a):
    for k in c.co_consts:
        if isinstance(k,types.CodeType): consts(k,a)
        elif isinstance(k,str): a.add(k)
        elif isinstance(k,tuple): a|={x for x in k if isinstance(x,str)}
    return a
def dropped(src):
    t=ast.parse(src); have=consts(compile(src,"f","exec"),set()); out=[];n=0
    for c in ast.walk(t):
        if isinstance(c,ast.Call) and ast.unparse(c.func)=="R.check" and c.args:
            p=[x.value for x in ast.walk(c.args[0]) if isinstance(x,ast.Constant) and isinstance(x.value,str)]
            n+=1
            if p and not any(x in have or any(x in h for h in have) for x in p[:1]): out.append((c.lineno,p[0][:60]))
    return n,out
n,d=dropped(s); print(d); print(f"RESULT dropped_checks={len(d)} of {n} checks")
L=s.splitlines(keepends=True); i=next(k for k,l in enumerate(L) if l.startswith("def _ct_uncertified")); blk=L[i:i+2]; del L[i:i+2]
j=next(k for k,l in enumerate(L) if l.startswith("for _tz_on, _rad, _hot in")); L[j:j]=blk
n,d=dropped("".join(L)); print(f"RESULT dropped_after_move={len(d)} of {n} checks")
