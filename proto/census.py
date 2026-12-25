"""usage: census.py <card.py> <www dir> <out.json>: classes with file:line, function names and the shared windows"""
import sys,re,json,types,bisect
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).parents[2]))
src=Path(sys.argv[1]).read_text()
a=src.index("def tokenize("); b=src.index("def _skip_string(")
t=src[a:b]
t=t.replace("strings: bool = False)","strings: bool = False, base: int = 0)",1)
t=t.replace("tokenize(src[inner_start:j - 1], strings)","tokenize(src[inner_start:j - 1], strings, base + inner_start)")
t=re.sub(r"out\.append\((.+)\)$",lambda m:"out.append(T(%s, base + i))"%m.group(1),t,flags=re.M)
t=re.sub(r"out\[seg\] = (.+)$",lambda m:"out[seg] = T(%s, base + seg_start)"%m.group(1),t,flags=re.M)
class T(str):
    def __new__(c,s,p): o=str.__new__(c,s); o.p=p; return o
import archscore.metrics.card as K
g={**K.__dict__,"T":T}; exec(compile(t,"tok","exec"),g); tok=g["tokenize"]
files=sorted(Path(sys.argv[2]).glob("*.js")); all_=[]; loc=[]
for f in files:
    s=f.read_text(); nl=[m.start() for m in re.finditer("\n",s)]
    for x in tok(s,True): all_.append(x); loc.append((f.name,bisect.bisect_left(nl,x.p)+1))
texts=all_; assert [str(x) for x in texts]==K.card_tokens(Path(sys.argv[2]).parents[2],True)
toks=["S" if x[:1] in "\"`" else str(x) for x in texts]
fns=K.functions(toks); units=K._units(toks,fns)
where={f"{fn[0]}@{k}":(loc[fn[1]][0],loc[fn[1]][1],loc[fn[3]][1]) for k,fn in enumerate(fns)}
def cls(groups): return groups
win={}
for u,n in units:
    for j in range(len(n)-19): win.setdefault(tuple(n[j:j+20]),{}).setdefault(u,j)
C=K.clone_copies(toks); R=K.rule_copies([str(x) for x in texts])
out={"clone":sum(map(len,C)),"rule":sum(map(len,R)),"dead":K.dead_definitions(toks),"functions":len(fns),"tokens":len(toks),"clones":[],"rules":[]}
of={u:i for i,c in enumerate(C) for u in c}; runs={}
for w,m in win.items():
    if len(m)>1: runs.setdefault(of[next(iter(m))],[]).append((tuple(sorted(m)),min(m.values()) if 0 else m,w))
for i,c in enumerate(C):
    pairs={}
    for mem,m,w in runs[i]: pairs.setdefault(mem,[]).append((m[mem[0]],w))
    det=[]
    for mem,ws in pairs.items():
        ws.sort(); s=list(ws[0][1]); 
        for (p,_),(q,w) in zip(ws,ws[1:]): s+= [w[-1]] if q==p+1 else ["  ||  "]+list(w)
        det.append({"members":list(mem),"windows":len(ws),"text":" ".join(s)})
    det.sort(key=lambda d:-len(d["members"])*d["windows"])
    out["clones"].append({"members":{u:where[u] for u in c},"shared":det})
for c in R:
    out["rules"].append({"members":[(m,where.get(m.rsplit(":",1)[0],("<module>",0,0))) for m in c]})
# text of each rule: recompute keys
import collections
keys=collections.defaultdict(set)
st=[str(x) for x in texts]; un=K._units(st,K.functions(st)); 
for u,body in un:
    for ci,ops in enumerate(K._chains(["S" if x[:1]=="`" else x for x in body])):
        for a in range(len(ops)):
            for b in range(a+2,len(ops)+1):
                k=K._rule_key(ops[a:b])
                if k: keys[k].add(f"{u}:{ci}")
    for ci,(tx,ex) in enumerate(K._templates(body)):
        for a in range(len(ex)):
            for b in range(a+2,len(ex)+1):
                k=K._rule_key(ex[a:b],tx[a+1:b],roots=True)
                if k: keys[("`",)+k].add(f"{u}:`{ci}")
ro={m:i for i,c in enumerate(R) for m in c}
for k,m in keys.items():
    m={x for x in m if x in ro}
    if len(m)>1: out["rules"][ro[next(iter(m))]].setdefault("keys",[]).append((len(m)," ".join(k)))
Path(sys.argv[3]).write_text(json.dumps(out,indent=0))
print({k:out[k] for k in("clone","rule","dead","functions","tokens")},"clone classes",len(C),"rule classes",len(R))
