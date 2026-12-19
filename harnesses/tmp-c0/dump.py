import sys, json
sys.path.insert(0, sys.argv[1]+"/tools/audit")
import text_ledger as tl
from pathlib import Path
want=[l.split("\t")[0] for l in open(sys.argv[2])]
files=sorted({w.split("#")[0] for w in want})
full={}
for f in files:
    for uid,line,kind,t in tl.units_of(f,(Path(sys.argv[1])/f).read_text(),"D5"):
        full[uid]=(f,line,kind,t)
missing=[w for w in want if w not in full]
print("missing",len(missing),missing[:5],file=sys.stderr)
json.dump([[w]+list(full[w]) for w in want if w in full],open(sys.argv[3],"w"))
