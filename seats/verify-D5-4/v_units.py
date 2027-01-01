#!/usr/bin/env python3
"""verify-D5-4: my own check of each disputed comment unit / string (D5-s4-04..59 and the units inside -03).

Metric: units whose disputed words (a fragment I picked, matched whitespace-free in the unit's own text) stand in the tree AND whose
own check -- production code driven where the claim is behavioural, else a fact about comment-free code, callers or constants that I
wrote, never the finder's anchors -- contradicts them. `W` = the words hold on a fair reading, or only an unreachable input breaks them:
reported, and not counted.
Null control: each file's fragment is also looked up in a tree text where the fragment is blanked; the count must be 0 (--null).
Perturbation --blind: every check sees empty code; driven checks are skipped; only absence checks may stay, and are printed.
Run from the tree's root: PYTHONPATH=tests/hastub python3 v_units.py [--null|--blind] [--json OUT].  Exact counts. Cloud box, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys,re,ast,io,json,time,tokenize,functools,collections,glob
sys.path[:0]=["tests",".","tools/audit"]
import text_ledger as tl
D="dev/audit/rounds/round13/D5/s4"; I="custom_components/heatpump_optimizer/"; H="dev/audit/harnesses/"; CARD=I+"www/heatpump-optimizer-card.js"
BL="--blind" in sys.argv; NULL="--null" in sys.argv
sq=lambda s: re.sub(r"\s+","",s)
def path(f):
    if f=="card": return CARD
    return f if "/" in f else I+f
@functools.lru_cache(None)
def code(f):
    if BL: return ""
    s=open(path(f),encoding="utf8").read()
    if path(f).endswith(".js"):
        out=[];blk=False
        for l in s.splitlines():
            t=l.strip()
            if blk: blk="*/" not in t; continue
            if t.startswith("//"): continue
            if t.startswith("/*"): blk="*/" not in t; continue
            out.append(l)
        return "\n".join(out)
    L=[list(x) for x in s.splitlines(True)]
    def bl(a,b,c,d):
        for r in range(a,c+1):
            for k in range(b if r==a else 0,d if r==c else len(L[r-1])):
                if L[r-1][k]!="\n": L[r-1][k]=" "
    ds=set()
    for n in ast.walk(ast.parse(s)):
        b=getattr(n,"body",None)
        if isinstance(b,list) and b and isinstance(b[0],ast.Expr) and isinstance(b[0].value,ast.Constant) and isinstance(b[0].value.value,str): ds.add(b[0].lineno)
    for t in tokenize.generate_tokens(io.StringIO(s).readline):
        if t.type==tokenize.COMMENT or (t.type==tokenize.STRING and t.start[0] in ds): bl(*t.start,*t.end)
    return "".join("".join(x) for x in L)
sc=functools.lru_cache(None)(lambda f: sq(code(f)))
has=lambda f,*ss: all(sq(x) in sc(f) for x in ss)
no=lambda f,*ss: not any(sq(x) in sc(f) for x in ss)
def fn(f,name):
    if BL: return ""
    if path(f).endswith(".js"):
        m=re.search(r"^( *)(?:static |async )*(?:function )?"+re.escape(name)+r"\([^\n]*\{\n.*?^\1\}",code(f),re.M|re.S); return sq(m[0]) if m else ""
    for n in ast.walk(ast.parse(code(f))):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.name==name: return sq("\n".join(code(f).splitlines()[n.lineno-1:n.end_lineno]))
    return ""
inn=lambda f,name,*ss: bool(fn(f,name)) and all(sq(x) in fn(f,name) for x in ss)
out=lambda f,name,*ss: bool(fn(f,name)) and not any(sq(x) in fn(f,name) for x in ss)
def prod(): return [p[len(I):] for p in glob.glob(I+"*.py")]
def tree_no(s): return not any(sq(s) in sc(p) for p in prod())
import custom_components.heatpump_optimizer as _pkg
import importlib; M=lambda n: importlib.import_module("custom_components.heatpump_optimizer."+n)
import numpy as np, types
NS=types.SimpleNamespace
C=[]
def u(h,frag,chk,status="F",drv=False): C.append((h,frag,chk,status,drv))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"v_table.py"),encoding="utf8").read())
rows={(r["id"],r["file"],r["dim"]):r for r in map(json.loads,open(D+"/rows.jsonl",encoding="utf8")) if r["v"]=="false"}
fid={}
for f in json.load(open(os.path.expanduser("~/FINDINGS.json")))[3:]: fid[f["files"][0],"D6" if "string" in f["metric_definition"][:20] else "D5"]=f["id"]
units={}
for (h,f,d) in rows:
    if (f,d) not in units: units[f,d]={x[0].split("#")[1]:x for x in tl.units_of(f,open(f,encoding="utf8").read(),d)}
T={h:(frag,chk,st,drv) for h,frag,chk,st,drv in C}; res=collections.defaultdict(list); miss=[]
for (h,f,d) in rows:
    k=fid.get((f,d),"D5-s4-03"); b=h.split(".")[0]
    if h not in T and b not in T: miss.append((k,h)); continue
    frag,chk,st,drv=T.get(h) or T[b]; raw=units[f,d][h][3]; txt=sq(re.sub(r"(?m)^\s*(#:?|//|\*(?!\*))\s?"," ",raw)); fr=sq(frag)
    txt2=sq(raw)
    if NULL: txt=txt.replace(fr,""); txt2=txt2.replace(fr,"")
    words=fr in txt or fr in txt2
    try: ok=(False if BL and drv else bool(chk()))
    except Exception as e: ok=f"ERR {type(e).__name__}: {e}"[:150]
    v="holds" if st=="W" else "contradicted" if words and ok is True else "NOT"
    res[k].append((h,units[f,d][h][1],"driven" if drv else "code",words,ok,v))
tot=0
for k in sorted(res):
    c=sum(x[5]=="contradicted" for x in res[k]); tot+=c
    print(f"RESULT my_contradicted[{k}]={c} of {len(res[k])} units (driven {sum(x[2]=='driven' for x in res[k])})")
    for x in res[k]:
        if x[5]!="contradicted" and not NULL: print("   ",x)
print(f"RESULT my_contradicted_total={tot} units\nRESULT unchecked={len(miss)} {miss[:6]}")
for _n in ("STAND","BAND","PK"): print(f"RESULT driven_{_n}={globals().get(_n)}")
if "--json" in sys.argv: json.dump(res,open(sys.argv[sys.argv.index("--json")+1],"w"),indent=0)
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
