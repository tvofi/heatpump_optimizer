"""mech_units.py: verifier's own check of the finder's line/name/path/text units (D5-s10-06..51).
Run from the baseline root, after build_units.py: PYTHONPATH=tests/hastub python3 $HOME/verify-D5-10/mech_units.py [--perturb]
Metrics (own definitions):
 name = a named identifier occurs in no tracked text of the tree outside the audit records and outside the file's own comment tokens (raw substring over every text file, not an identifier set)
 path = the quoted path neither exists nor is the suffix of an existing path
 line = the cited file:line lies past the file's end, or no code-like word of the unit (len>=5) stands on lines N-5..N+5 of the cited file
--perturb replaces each cited line by the finder's target line / each name by an existing one; counts must go to zero."""
import json,re,os,sys,subprocess,io,tokenize,collections
here=os.path.dirname(os.path.abspath(__file__)); R=[r for r in json.load(open(here+"/out/units.json")) if r["state"]=="FALSE"]
P="--perturb" in sys.argv
files=[os.path.join(d,f) for d,_,fs in os.walk(".") for f in fs if "/.git" not in d and "dev/audit/rounds" not in d and "node_modules" not in d and "__pycache__" not in d and f.endswith((".py",".mjs",".js",".sh",".md",".mdc",".json",".yml",".yaml",".txt"))]
T={f[2:]:open(f,errors="replace").read() for f in files}
def code(f):
    s=T[f]
    if f.endswith(".py"):
        try:
            L=s.splitlines()
            for t in tokenize.generate_tokens(io.StringIO(s).readline):
                if t.type==tokenize.COMMENT: L[t.start[0]-1]=L[t.start[0]-1][:t.start[1]]
            return "\n".join(L)
        except Exception: return s
    return s
C={f:code(f) for f in T}
out=[];n=collections.Counter()
for r in R:
    t=r["unit"]["text"] if isinstance(r["unit"],dict) else ""
    k=r["kind"]
    if k=="name":
        w=r["want"].split(","); w=["harness"]*len(w) if P else w
        hits={x:[f for f in C if re.search(rf"\b{re.escape(x)}\b",C[f])][:4] for x in w}
        bad=all(not h for h in hits.values()); ev=str(hits)
    elif k=="path":
        w="README.md" if P else r["want"]; bad=not os.path.exists(w) and not any(f.endswith("/"+w) for f in T); ev=w
    elif k=="line":
        fact=json.loads(r["fact"]); ev=[];bad=True
        for p,x in fact:
            L=T[p].splitlines(); tgt=[i for i,l in enumerate(L,1) if x in l]
            cites=[int(a) for a in re.findall(r"(?<![\w.#])(?:L|:)?(\d{3,5})\b",re.sub(r"#\d+","",t))]
            if P and tgt: cites=tgt[:1]
            words={w for w in re.findall(r"[A-Za-z_]\w{4,}",t)}-{"GUARD","guard","after","above","below","which","mutant","reads","return","False","CONST","where","there","other","value","would","these","float","config","const"}
            for c in cites:
                near=" ".join(L[max(0,c-6):c+5]); hit=sorted(w for w in words if re.search(rf"\b{re.escape(w)}\b",near))
                past=c>len(L); d=min((abs(i-c) for i in tgt),default=None)
                if P: hit=["x"] if d==0 else hit
                ev.append(dict(file=p,cite=c,len=len(L),past=past,target=tgt[:4],dist=d,words_near=hit[:6]))
                if not past and hit and (P or d is None or d<=5): bad=False
    else: continue
    n[k,bad]+=1; out.append((r["uid"],k,bad,t,ev,(r["ledger"] or [""]*7)[6]))
print(dict(n))
if not P: json.dump(out,open(here+"/out/mech.json","w"),indent=1)
if not P:
    for o in out:
        if not o[2]: print("SUSPECT",o[0],o[1],o[3][:300],o[4])
for k in("line","name","path"): print(f"RESULT {k}_false={n[k,True]} units of {n[k,True]+n[k,False]}{' (perturbed)' if P else ''}")
