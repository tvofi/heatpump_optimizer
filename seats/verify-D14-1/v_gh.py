#!/usr/bin/env python3
"""Findings D14-s1-03, -04 (GitHub half), -74. Own recount from the RAW check rows of the committed slice; GitHub is not read.
Metric 03: merges with a check name whose latest conclusion is a failure at the merge and success at parent 1 (strict pair).
Null 03: the reverse direction (failure at parent 1, success at the merge) in the same merges.
Metric 74: slice rows by reason, and orphaned rows by age cut.
Run (repo root): python3 $HOME/verify-D14-1/v_gh.py"""
import json,collections as C,datetime as D
d=json.load(open('dev/audit/rounds/round13/D14/s1/gh_slice.json'))
BAD={'failure','timed_out','action_required','startup_failure','cancelled'}
it=d['merge_red']['items']
print('KEYS',{k:type(v).__name__ for k,v in it[0].items()})
def latest(rows):
    o={}
    for r in sorted(rows,key=lambda r:r.get('started_at') or ''): o[r['name']]=r['conclusion']
    return o
fwd=rev=real=0; fam=C.Counter()
for i in it:
    pk=[k for k in i if 'parent1' in k and isinstance(i[k],list) and i[k] and isinstance(i[k][0],dict)]
    M=latest(i['merge_checks']); P=latest(i[[k for k in pk if 'check' in k][0]]) if any('check' in k for k in pk) else {}
    B=BAD-{'cancelled'}
    f=[n for n in M if M[n] in B and P.get(n)=='success']; r=[n for n in M if P.get(n) in B and M[n]=='success']
    oth=[(n,P.get(n)) for n in M if M[n] in B and P.get(n)!='success']
    fwd+=bool(f); rev+=bool(r)
    k=[n for n in f if not any(x in n for x in('nightly','validate-hacs'))]; real+=bool(k)
    for n in f: fam[n]+=1
    if f or r or oth: print(i['merge_sha'][:10],i['committed_at'],'success->fail',f,'| fail->success',r,'| other fails',oth)
print(f'RESULT strict_reddened={fwd} of {len(it)} merges'); print(f'RESULT reverse_greened={rev} merges'); print(f'RESULT strict_excluding_external_lanes={real} merges'); print('FAM',dict(fam))
n=[bool({x if isinstance(x,str) else x['name'] for x in i['reddened_by_merge']}) for i in it]
print('leave-one-out reddened range',sum(n)-1,sum(n))
o=d['orphans']; print('ORPH',C.Counter((x['reason'],x['orphaned']) for x in o))
for x in o:
    if x['orphaned'] or x['reason'] not in('no_body',): print('  ',x)
for c in (2,24,48,72): print(f'RESULT stranded_older_than_{c}h={sum(x["orphaned"] and x["age_h"]>c for x in o)}')
for i in d['rebuy_items']:
    v=i['verdicts']; T=[D.datetime.fromisoformat(x[0].replace('Z','+00:00')) for x in v]
    for a in range(len(v)):
        for b in range(a):
            if v[a][1]==v[b][1]: print('PAIR',i['pr'],(T[a]-T[b]).total_seconds(),'s',v[b][4],v[a][4])
print('RESULT prs_examined',len(d['rebuy_items']))
