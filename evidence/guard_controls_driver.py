import ast, json, sys, tempfile, importlib.util
from pathlib import Path
ROOT = Path("/root/wt")
spec = importlib.util.spec_from_file_location("ffz", ROOT/"dev/audit/harnesses/features_freeze.py")
ffz = importlib.util.module_from_spec(spec); spec.loader.exec_module(ffz)
SRC=(ROOT/ffz.FROZEN_SCRIPT).read_text(); MAN=json.loads((ROOT/ffz.MANIFEST).read_text())
LIVE=ffz.tree_refusals(ROOT)
def stmt(text,name):
    n=[n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name][0]
    return n.lineno,n.end_lineno,"".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
P=(ROOT/ffz.PLANTS).read_text(); PP="tests/features_plan.py"; PL=(ROOT/PP).read_text()
rp=ffz.refusals(SRC,MAN,{PP:PL+"\n\n"+stmt(P,"_PaCoord")[2]},plants_source=P)
a,b,_=stmt(PL,"_DsArb"); L=PL.splitlines(keepends=True)
tw="".join(L[:a-1]+[stmt(SRC,"_DsArb")[2]]+L[b:])
rt=ffz.refusals(SRC,MAN,{PP:tw},plants_source=P)
res={}
res["live"]=LIVE==[]
res["copy"]=(len(rp)==1 and " binds _PaCoord," in rp[0] and len(rt)==2 and " binds _DsArb," in rt[0] and " binds _ds_split," in rt[1] and LIVE==[])
def cp(seam,frozen="",plants="K = 1\n\n\ndef f():\n    return K\n"):
    pt=ast.parse(plants)
    return sorted(x for n in ffz.copies(ast.parse(seam),[ast.parse(frozen),pt],frozenset(x for m in pt.body for x in ffz._binds(m))) for x in ffz._binds(n))
F="\n\n\ndef f():\n    return K\n"
c={"import from plants":cp("from plants import K"+F),"own K":cp("K = 2"+F),"copied K":cp("K = 1"+F),
"K from elsewhere":cp("from other import K"+F),"the frozen file's import":cp("from other import K"+F,frozen="from other import K\n",plants="def f():\n    return K\n"),
"K unbound":cp(F),"f rewritten":cp("K = 1\n\n\ndef f():\n    return K + 0\n"),"comments and layout":cp("K = 1  # one\n\n\ndef f():  # the same\n\n    return (K)\n")}
res["resolution"]=c=={"import from plants":["f"],"own K":[],"copied K":["K","f"],"K from elsewhere":[],"the frozen file's import":["f"],"K unbound":["f"],"f rewritten":["K"],"comments and layout":["K","f"]}
with tempfile.TemporaryDirectory() as t:
    T=Path(t); (T/"tests").mkdir(); (T/ffz.FROZEN_SCRIPT).write_text("X = 0\n")
    (T/ffz.MANIFEST).write_text(json.dumps({"lines":1,"seam_pins":{},"spans":[]})); (T/"tests/features_plan.py").write_text("K = 1\n")
    bare=ffz.tree_refusals(T); (T/ffz.PLANTS).write_text("K = 1\n"); wp=ffz.tree_refusals(T)
res["tree"]=bare==[] and len(wp)==1
print(" ".join(f"{k}={'PASS' if v else 'FAIL'}" for k,v in res.items()))
