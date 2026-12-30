# own reader: raw JSON only, no roster_lib. usage: facts.py <round> <ref>
import json,re,subprocess,sys,pickle,os
n,ref=int(sys.argv[1]),sys.argv[2]
f=f"dev/programme/rosters/wave-r{n}-groups.json"
def g(*a,**k): return subprocess.run(["git",*a],capture_output=True,check=True,**k).stdout
rows=[l.split() for l in g("log","--first-parent","--format=%ct %H",ref,"--",f).decode().splitlines()]
rows=sorted((int(a),b) for a,b in rows)
CL={"done","rca-done","absorbed","refused","deferred"}
import importlib.util
MARK=re.compile(r" \[(implemented|moved|dismissed): ([^\]\n]+)\]\Z")
def load(c): return json.loads(g("show",f"{c}:{f}"))
leg={}
if n==10:
    for x in load("a4c9fa3d629017fb1a0e5394bbae79cdbdfa4f9b")["groups"]:
        if (x.get("resume") or {}).get("stage") in CL: leg[x["group"]]={c for c in x.get("carry") or [] if isinstance(c,str)}
p=subprocess.Popen(["git","cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
out=[]
for t,c in rows:
    p.stdin.write(f"{c}:{f}\n".encode()); p.stdin.flush()
    z=int(p.stdout.readline().split()[2]); raw=p.stdout.read(z); p.stdout.read(1)
    S={}
    G={x["group"]:x for x in json.loads(raw).get("groups",[])}
    st={k:(x.get("resume") or {}).get("stage") for k,x in G.items()}
    op={k for k in G if st[k] not in CL}
    post={k for k in op if (G[k].get("kind")=="owner-step" and re.search(r"after the .*\b(stamp|closeout)\b",str((G[k].get("resume") or {}).get("next_step") or ""),re.I)) or any("STAMP-ROUND-MAJOR" in a for a in G[k].get("after") or [])}
    while True:
        m={k for k in op-post if any(a in post for a in G[k].get("after") or [])}
        if not m: break
        post|=m
    pend={k:sum(1 for y in x.get("carry") or [] if not (isinstance(y,str) and MARK.search(y)) and not (isinstance(y,str) and y in leg.get(k,()))) for k,x in G.items()}
    dis={k for k in op if st[k]=="carries-open" and re.fullmatch(r"[0-9a-f]{7,40}",str((G[k].get("resume") or {}).get("commit") or "")) and not pend[k]}
    todo=op-post-dis
    out.append(dict(t=t,c=c,todo=todo,st=st,strand={k:v for k,v in pend.items() if v and st[k] in CL},after={k:[a for a in G[k].get("after") or [] if a in todo] for k in todo}))
p.stdin.close()
pickle.dump(out,open(os.environ["HOME"]+f"/facts{n}.pkl","wb")); print(n,len(out))
