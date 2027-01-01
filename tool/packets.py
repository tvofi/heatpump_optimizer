"""packets.py REPO SAMPLE OUT: for each sampled unit, its sentence at the finders' baseline, the merge that wrote it, and the later merges of the code it cites"""
import json,subprocess,sys,re,os,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
REPO,S,OUT=sys.argv[1:4]
def g(*a,ok=True):
    r=subprocess.run(["git","-C",REPO,*a],capture_output=True,text=True); return r.stdout
base={}
def baseline(seat):
    if seat not in base:
        t=g("show",f"origin/handoff-wip/finder-r13-{seat}:seats/{seat}/REPORT.json")
        base[seat]=json.loads(t)["baseline_sha"] if t else g("rev-parse","origin/main").strip()
    return base[seat]
L=json.load(open(S)); wt={}
for s in L: baseline(s["seat"])
for sha in set(base.values()):
    d=tempfile.mkdtemp(); g("worktree","add","--detach","-f",d,sha); wt[sha]=d
print("baselines",collections.Counter(base.values()))
units={}
sys.path.insert(0,os.path.join(REPO,"tools/audit"))
import text_ledger
def unit(s):
    d=wt[base[s["seat"]]]; p=s["unit"].split("#")[0]
    if (d,p) not in units:
        u={}
        for dim in ("D5","D6"):
            try:
                for uid,line,kind,t in text_ledger.enumerate_units(d,[p],dim): u[uid]=(line," ".join(t.split()))
            except Exception as e: print("units",p,dim,repr(e)[:100])
        units[d,p]=u
    line,t=units[d,p].get(s["unit"],(0,"??")); s["line"]=line; return t
for s in L: s["sentence"]=unit(s)
CITE=re.compile(r"([\w./-]+\.(?:py|js|mjs|sh|json|yml|yaml|md)):(\d+)(?:-(\d+))?")
ls={sha:g("ls-tree","-r","--name-only",sha).splitlines() for sha in set(base.values())}
def blame(s):
    sha=base[s["seat"]]; s["baseline"]=sha; s["cited"]=[]
    for f,a,b in dict.fromkeys(CITE.findall(s["text"]+" "+s["evidence"])):
        full=[x for x in ls[sha] if x==f or x.endswith("/"+f)]
        if len(full)!=1: continue
        a=int(a); b=min(int(b or a),a+14) if int(b or a)>=a else a+5
        r=g("blame","--first-parent","-s","--abbrev=10","-L",f"{a},{b}",sha,"--",full[0]).splitlines()
        seen=collections.OrderedDict((l.split()[0].lstrip("^"),0) for l in r)
        s["cited"].append(dict(at=f"{full[0]}:{a}-{b}",code=[l.split(")",1)[-1][:160] for l in r][:12],merges=[g("log","-1","--format=%h %cs %s",c).strip()[:130] for c in list(seen)[:5]]))
    return s
def birth(s):
    p=s["unit"].split("#")[0]; words=s["sentence"]
    src=open(os.path.join(wt[base[s["seat"]]],p)).read()
    # longest run of the sentence that stands on one line of the file
    best=""
    for line in src.splitlines():
        ws=words.split()
        for i in range(0,max(1,len(ws)-3),1):
            j=i+4
            if " ".join(ws[i:j]) in line:
                while j<len(ws) and " ".join(ws[i:j+1]) in line: j+=1
                c=" ".join(ws[i:j]); best=c if len(c)>len(best) else best
    s["needle"]=best[:200]
    s["births"]=g("log","--first-parent","--reverse","--format=%h %cs %s","-S"+best[:200],base[s["seat"]],"--",p).splitlines()[:5] if best else []
    paths=[p]
    if s["births"]:  # the file may have moved: look for an older home among the documents
        h0=s["births"][0].split()[0]
        src=[l.split("\t")[1] for l in g("show","--first-parent","-M50","--diff-filter=R","--name-status","--format=",h0).splitlines() if l.endswith("\t"+p)]
        if src: paths=src
    s["births_any_path"]=(g("log","--first-parent","--reverse","--format=%h %cs %s","-S"+best[:200],base[s["seat"]],"--",*paths).splitlines()[:2] if paths!=[p] else s["births"][:2]) if best else []
    return s
with ThreadPoolExecutor(4) as ex: L=list(ex.map(lambda s: blame(birth(s)),L))
json.dump(L,open(OUT,"w"),indent=1)
print("no sentence",[s["n"] for s in L if s["sentence"]=="??"],"no birth",[s["n"] for s in L if not s["births"]])
for s in L: print(s["n"],s["sentence"][:110],"||",(s["births_any_path"] or ["-"])[0][:60],"||",len(s["cited"]))
