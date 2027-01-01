"""D7-s1-02. Metric: name_kept rows whose class typing.is_protocol says is a Protocol AND whose name is loaded off a parameter annotated with that Protocol.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-1/v_protocol.py
Null: rows of non-Protocol classes. Leave-one-Protocol-out printed."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); import vlib as V
import ast, collections, importlib, typing
import structure as S
tr=V.st_trees(S); pkg=S.Package(tr)
rows=S.live_census(tr,pkg,S.ReceiverTypes(pkg),ha_loaded=S.ha_loaded_modules(tr))[2]
print("  a row:",rows[0]); by=collections.Counter(); typed=0; other=[]
mods={p.stem:importlib.import_module("heatpump_optimizer."+".".join(p.relative_to(V.P).with_suffix("").parts)) for p in V.files() if p.stem!="__init__"}
owners={}
for m in mods.values():
    for n,o in vars(m).items():
        if isinstance(o,type) and o.__module__==m.__name__: owners.setdefault(n,o)
loads=collections.defaultdict(set)   # Protocol name -> names loaded off parameters/self slots annotated so
for p,t in tr:
    for f in ast.walk(t):
        if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)):
            ann={a.arg:ast.unparse(a.annotation) for a in (*f.args.posonlyargs,*f.args.args,*f.args.kwonlyargs) if a.annotation}
            for n in ast.walk(f):
                if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id in ann:
                    for w in ast.walk(ast.parse(ann[n.value.id].strip("'\""),mode="eval")):
                        if isinstance(w,ast.Name): loads[w.id].add(n.attr)
for r in rows:
    c,name=r[1],r[2]
    if c in owners and typing.is_protocol(owners[c]):
        by[c]+=1; typed+=name in loads[c]
        if name not in loads[c]: print("  not loaded off a parameter so annotated:",c,name)
    else: other.append((r[0],c,name))
n=sum(by.values()); print("  by Protocol:",dict(by)); print("  the rest:",other)
V.R("rows",len(rows)); V.R("rows_on_protocols",n); V.R("rows_on_protocols_with_typed_load",typed); V.R("protocol_classes",len(by))
for k in by: V.R(f"without_{k}",f"{n-by[k]} of {len(rows)-by[k]}")
V.tail()
