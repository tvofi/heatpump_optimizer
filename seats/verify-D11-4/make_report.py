"""make_report.py: writes REPORT.json and REPORT.md from the votes below. RUN: python3 make_report.py"""
import json, os
H=os.path.dirname(os.path.abspath(__file__)); V=json.load(open(H+'/votes.json'))
K=('id','vote','severity','value','metric_definition','method','attacks','reproduced','independent_value','reachable','class','seam_rule_enumerates')
for v in V: assert set(v)==set(K) and all(str(v[k]).strip() for k in K), v['id']
json.dump({'unit':'verify-D11-4','votes':V},open(H+'/REPORT.json','w'),indent=1)
o=['# verify-D11-4: votes on 7 findings of D11-s3','','Box: 4 vCPU, 15 GB, shared; every number here is a count and does not move with load. load1 4 to 27 during the runs, thread_factor 1.0.','Sandboxed runs need a clone with its own objects: a `git clone --shared` clone borrows from a path sandbox.sh hides, and its git calls fail. My first runs were on such clones, were discarded and taken again.','']
for v in V: o+=[f"## {v['id']}: {v['vote']}, {v['severity']}",'']+[f"- {k}: {v[k]}" for k in K[3:]]+['']
open(H+'/REPORT.md','w').write('\n'.join(o)); print({x:sum(v['vote']==x for v in V) for x in ('verify','weaken','refute','unresolved')})
