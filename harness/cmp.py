"""Main and round 1 from the review's stored table (same trees), this repair from the runs here."""
import json,os,re,subprocess
O=os.path.expanduser("~/out/")
g=lambda t,c: next((json.loads(l[7:]) for l in open(f"{O}{t}-{c}.txt") if l.startswith("RESULT")),None) if os.path.exists(f"{O}{t}-{c}.txt") else None
txt=subprocess.run(["git","-C",os.getcwd(),"show","origin/rev-tank:RESULT.md"],capture_output=True,text=True).stdout
T={}
for l in txt.splitlines():
    p=[x.strip() for x in l.strip("|").split("|")]
    if l.startswith("| ") and len(p)==8 and p[0]!="Case": T[p[0]]=p
print("| Case | Needs | Tank at return: main | round 1 | now | Room: main / now | Cost: main / round 1 / now | Starts: main / round 1 / now | Switchings: round 1 / now |\n|---|---|---|---|---|---|---|---|---|")
cold=[];lost=[];n=0
for c,p in T.items():
    h=g("final",c) or g("head",c)
    if not h: print("MISSING",c); continue
    n+=1; m,r=float(p[2]),float(p[3]); rm=p[4].split(" / "); co=p[5].split(" / "); st=p[6].split(" / ")
    if h["tank"]<m-.05: cold.append((c,m,h["tank"]))
    if h["tank"]<r-.05: lost.append((c,m,r,h["tank"]))
    print(f"| {c} | {p[1]} | {m} | {r} | {h['tank']} | {rm[0]} / {h['room']} | {co[0]} / {co[1]} / {h['cost']} | {st[0]} / {st[1]} / {h['starts']} | {p[7]} / {h['flips']} |")
print("\nrows",n,"of",len(T)); print("colder than main:",cold); print("colder than round 1:",lost)
print("still under need, now:",[(c,p[1],p[3],(g("final",c) or g("head",c))["tank"]) for c,p in T.items() if p[1]!="None" and (g("final",c) or g("head",c))["tank"]<float(p[1])])
for t,i in (("base",0),("r1",1)):
  for c in T:
    h=g(t,c)
    if h: a=(float(T[c][2+i]),float(T[c][5].split(" / ")[i]),int(T[c][6].split(" / ")[i])); b=(h["tank"],h["cost"],h["starts"]); print("control",t,c,"same" if a==b else f"DIFFERS {a} {b}")
