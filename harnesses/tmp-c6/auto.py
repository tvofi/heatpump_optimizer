import json, re, sys, subprocess
sys.path.insert(0, "wt/tools/audit")
import text_ledger as tl
U=json.load(open("tmp-c6/units.json"))
def clean(t):
    return "\n".join(re.sub(r"^\s*#+ ?","",l) for l in t.splitlines())
long=[]
for u in U:
    for s in tl.sentences(clean(u["text"])):
        n=len(s.split())
        if n>40: long.append((u["id"],u["line"],n,s[:160]))
for x in long: print("LONG",*x,sep="\t")
print(len(long), "long sentences in", len({x[0] for x in long}),"units")
