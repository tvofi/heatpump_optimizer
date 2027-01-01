"""sites.py: each removed row's `old` line absent and its anchor absent from the tool's own inventory at the head; each added row's present."""
import sys, json, subprocess
sys.path.insert(0,"tests"); sys.argv=["x"]
import mutation_table as m
B,H="19c40b7126","d8512edaa3"
def g(*a): return subprocess.run(["git",*a],capture_output=True,text=True,check=True).stdout
d=[l.split("\t") for l in g("diff","--no-renames","--name-status",B,H,"--","tests/mutation_ledger").splitlines()]
print([n for n in dir(m) if any(k in n.lower() for k in("site","anchor","invent"))])
for st,p in d:
    r=json.loads(g("show",f"{B if st=='D' else H}:{p}")); f,fn=r["anchor"].split(" ")[0].split(":")
    src=open(f).read().splitlines()
    print(st,r["anchor"].split("/")[-1],"| line occurrences at head:",src.count(r["old"]))
print("removed",sum(s=="D" for s,_ in d),"added",sum(s=="A" for s,_ in d),"modified",sum(s=="M" for s,_ in d))
