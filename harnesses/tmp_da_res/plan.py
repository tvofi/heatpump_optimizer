import json,collections
P=json.load(open('tmp_da_res/pairs.json'))
PRIV={55,57,58,59,164,252,254,372}
rows={}
for c in ['c_en_00','c_en_01','c_en_02']:
  for l in open(f'ledger/rows_{c}.tsv').read().splitlines():
    r=l.split('\t'); rows[r[0]]=r
import sys; sys.path.insert(0,'tmp_da_res')
# text->en rows
bytext=collections.defaultdict(list)
for o in P:
  for e in o['en']: bytext[e['text']].append(e)
# also all en rows: need text for all; reuse map via pairs only (good enough) 
ok=lambda e: e['verdict'] in('true','false','stale') and e['cmd']
plan={}
for k,o in enumerate(P):
  if k in PRIV: plan[k]=('keep',None); continue
  e=o['en'][o['i']]
  if ok(e): plan[k]=('adopt',e); continue
  alt=[x for x in bytext[e['text']] if ok(x)]
  if alt: plan[k]=('adopt',alt[0]); continue
  plan[k]=('manual',e)
json.dump({k:(a,b) for k,(a,b) in plan.items()},open('tmp_da_res/plan.json','w'),ensure_ascii=False)
print(collections.Counter(a for a,b in plan.values()))
for k,(a,b) in plan.items():
  if a=='manual': print(k,b['verdict'],P[k]['kp'].split('/')[-1],'|',b['text'][:120])
