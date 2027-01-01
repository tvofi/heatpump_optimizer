# For each private crossing of the pin: the named function's top-level statement count and whether it holds a clone window
import sys,ast
from pathlib import Path
T=Path('$PINS/u1/code/9b111749ab/tools/audit/archscore'); sys.path.insert(0,str(T.parent)); sys.path.insert(0,'$PINS/u1/code/9b111749ab/tests')
from archscore import counters as K, vector as V
from archscore.metrics import layering as L, common as C
root=Path('$PINS/u1/tree/7952d8f9')
P=root/'custom_components/heatpump_optimizer'
S=V.load_structure(root)
_,_,cr=L.graph(C.load(str(root)))
def find(mod,n):
    for f in ast.parse((P/f'{mod}.py').read_text()).body:
        if getattr(f,'name',None)==n: return f
todo=sorted({c.split(' -> ')[1] for c in cr})+['setpoint_check._setpoint_and_unit','inputs.parse_bool','inputs.normalize_price_per_kwh']
for t in todo:
    mod,n=t.split('.')
    f=find(mod,n)
    body=[s for s in f.body if not (isinstance(s,ast.Expr) and isinstance(s.value,ast.Constant))]
    blocks=[b for x in ast.walk(f) for _,b in ast.iter_fields(x) if isinstance(b,list) and b and isinstance(b[0],ast.stmt)]
    def size(s): return K._window_size(s,{})
    best=0
    for b in blocks:
        s=[size(x) for x in b if not (isinstance(x,ast.Expr) and isinstance(x.value,ast.Constant))]
        for i in range(len(s)):
            for j in range(i+1,len(s)): best=max(best,s[i]+s[j])
    print(t,'top_statements',len(body),'largest_window_nodes',best,'min',S.DUP_MIN_NODES)
