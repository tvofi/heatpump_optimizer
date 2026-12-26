import sys, builtins, re
sys.path[:0]=["tests","tests/hastub","custom_components"]
src=open("tests/entities.py").read().splitlines()
a=next(i for i,l in enumerate(src) if l.startswith('R.section("P2: one fact'))
b=next(i for i,l in enumerate(src) if l.startswith("# D17-s3-51's consumers census"))
import ast, json, os, functools, asyncio, itertools, collections, inspect, textwrap
from pathlib import Path
class Rec:
    def __init__(s): s.n=0; s.f=[]
    def section(s,*a,**k): print("section",*a)
    def check(s,name,ok,detail=""):
        s.n+=1; print(("ok   " if ok else "FAIL "),name[:150]);
        if not ok: print("   ",str(detail)[:1500])
g=dict(globals()); g["R"]=Rec(); g["__file__"]="tests/entities.py"; g["__name__"]="slice"
from collections import Counter, defaultdict
from heatpump_optimizer import const
g["const"]=const
code="\n"*a+"\n".join(src[a:b])
while True:
    try:
        exec(compile(code,"tests/entities.py","exec"),g); break
    except NameError as e:
        n=e.name; hits=[i for i,l in enumerate(src[:a]) if re.match(rf"({n} *=|(import|from) .*\b{n}\b|(async )?def {n}\b|class {n}\b)",l)]
        if not hits or n in g.get("_tried",()): raise
        g.setdefault("_tried",set()).add(n)
        t=ast.parse("\n".join(src)); node=[x for x in t.body if x.lineno<=hits[-1]+1<=x.end_lineno][-1]
        print("pull",n,node.lineno); exec(compile(ast.Module([node],[]),"tests/entities.py","exec"),g)
print("checks",g["R"].n)
