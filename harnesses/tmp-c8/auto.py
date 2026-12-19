import sys, json, re, subprocess
sys.path.insert(0, "tools/audit")
import text_ledger as t
us=json.load(open(sys.argv[1]))
src=open("custom_components/heatpump_optimizer/coordinator.py").read()
# C5 long sentences
long=[]
for uid,line,kind,txt in us:
    body=re.sub(r"^\s*#\s?","",txt,flags=re.M)
    for s in t.sentences(body):
        n=len(s.split())
        if n>40: long.append((uid,line,n,s[:120]))
print("LONG", len(long), len({l[0] for l in long}))
json.dump(long, open(sys.argv[2],"w"))
# C2 identifiers in backticks / :func:
names=set()
per={}
for uid,line,kind,txt in us:
    ids=set(re.findall(r"``([^`]+)``|`([^`]+)`", txt))
    ids={a or b for a,b in ids}
    ids|=set(re.findall(r":(?:func|meth|class|attr|data|mod):`~?([^`]+)`", txt))
    for i in ids:
        i=i.strip()
        if re.fullmatch(r"[A-Za-z_][\w.]*(\(\))?", i):
            per.setdefault(i.rstrip("()"),[]).append((uid,line))
missing=[]
for name,locs in per.items():
    last=name.split(".")[-1]
    r=subprocess.run(["git","grep","-q","-w","-F",last,"--","custom_components","tests","tools","dev","docs"],capture_output=True)
    if r.returncode!=0: missing.append((name,locs))
print("NAMES", len(per), "MISSING", len(missing))
for m in missing: print(m[0], [l[1] for l in m[1]])
