import json,re,sys
U=json.load(open("units.json"))
def clean(t,kind):
    if kind=="comment":
        t="\n".join(re.sub(r'^\s*#+:? ?','',l) for l in t.splitlines())
    return t
def sents(c):
    out=[]
    for para in re.split(r'\n\s*\n',c):
        flat=" ".join(para.split())
        # bullets as separate
        for part in re.split(r'(?:^|\s)[-*] (?=\S)',flat):
            out+= re.split(r'(?<=[.!?;])\s+(?=[A-Z`(#*"\'0-9:])',part)
    return out
filt=sys.argv[1] if len(sys.argv)>1 else ""
for uid,f,line,kind,t in U:
    if filt not in f: continue
    c=clean(t,kind)
    for s in sents(c):
        n=len(s.split())
        if n>40: print(f"{uid.split('/')[-1]}\t{line}\t{n}\t{s[:400]}")
