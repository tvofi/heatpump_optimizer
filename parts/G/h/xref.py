"""Cross-reference check: an en string that quotes another key's en label
verbatim (a UI name) must quote that key's fi label in fi. Prints candidates."""
import sys,re,collections
sys.path.insert(0,'/tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partG/h')
from flat import *
s=load('strings.json'); f=load('translations/fi.json')
# labels: short strings (<=6 words), capitalised, from data/, name, title, state options
lab={}
for k,v in s.items():
    if not isinstance(v,str): continue
    if re.search(r'/(data|name|state/[^/]+|selector/[^/]+/options/[^/]+)$',k) or k.endswith('/name') or '/data/' in k:
        if 2<=len(v.split())<=6 and '{' not in v:
            lab.setdefault(v,set()).add(f[k])
CI="--ci" in sys.argv
rows=[]
for k,v in s.items():
    if not isinstance(v,str) or len(v.split())<8: continue
    for L,fis in lab.items():
        if re.search(r"\b"+re.escape(L)+r"\b",v, re.I if CI else 0):
            fv=f[k]
            ok=any(x.lower() in fv.lower() for x in fis)
            # stem match: first 5 letters of each word of fi label
            stem=any(all(w[:5].lower() in fv.lower() for w in x.split() if len(w)>3) for x in fis)
            rows.append((k,L,sorted(fis),ok,stem))
bad=[r for r in rows if not r[3] and not r[4]]
print('refs',len(rows),'exact',sum(r[3] for r in rows),'stem_only',sum((not r[3]) and r[4] for r in rows),'miss',len(bad))
for r in bad: print(r[0],'|',r[1],'|',r[2])
