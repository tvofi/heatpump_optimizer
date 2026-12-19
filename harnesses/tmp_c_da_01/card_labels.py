#!/usr/bin/env python3
"""D6 c_da_01 harness: a da.json text that quotes a dashboard-card label must quote the card's own Danish label.
Usage (from the tree root): python3 card_labels.py [ROOT]
Key: for each da.json string leaf, each quoted phrase whose en.json counterpart quotes an English card label
(heatpump-optimizer-card.js `en` block) is compared with the card's `da` value for the same card key.
Prints RESULT false_rows=<n> (mismatches) and RESULT checked=<n>."""
import json,re,sys,os
root=sys.argv[1] if len(sys.argv)>1 else '.'
P=os.path.join(root,'custom_components/heatpump_optimizer/')
src=open(P+'www/heatpump-optimizer-card.js').read()
def block(lang):
    m=re.search(r'\n  '+lang+r': \{\n(.*?)\n  \},?\n',src,re.S)
    return dict(re.findall(r'^\s*"([\w.\-]+)":\s*"((?:[^"\\]|\\.)*)"',m.group(1),re.M))
cen,cda=block('en'),block('da')
inv={}
for k,v in cen.items(): inv.setdefault(v,[]).append(k)
def leaves(v,path=()):
    if isinstance(v,dict):
        for k,x in v.items(): yield from leaves(x,path+(k,))
    elif isinstance(v,str): yield '/'.join(path),v
en=dict(leaves(json.load(open(P+'translations/en.json')))); da=dict(leaves(json.load(open(P+'translations/da.json'))))
Q=re.compile(r'"([^"]{3,80})"')
bad=chk=0
for p,e in en.items():
    d=da.get(p,'')
    dq=Q.findall(d)
    for q in Q.findall(e):
        if q in inv and len(q.split())>=2:
            chk+=1
            want=[cda.get(k) for k in inv[q]]
            if not any(w in dq for w in want if w):
                bad+=1; print(f'MISMATCH {p}: en quotes card "{q}" ({inv[q]}); card da={want}; da.json quotes={dq}')
print(f'RESULT checked={chk}'); print(f'RESULT false_rows={bad}')
