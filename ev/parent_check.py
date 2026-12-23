"""Reviewer's check: merges counted in reddened_* whose parent1 has no completed success/neutral/skipped run of the reddened check
(R9-RC-POSTREVIEW-MERGE.md F5 needs the parent GREEN)."""
import json,sys
for f in sys.argv[1:]:
    r=json.load(open(f))['rows']['N-postreview-merge-red']
    n=e=0
    for i in r['items']:
        if not i['reddened_non_main']: continue
        n+=1; p={c['name']:c['conclusion'] for c in i['parent1_checks']}
        obs={k:p.get(k,'NO-RUN-AT-PARENT') for k in i['reddened_non_main']}
        e+= not p
        print(i['merge_sha'],'parent1',i['parent1_sha'][:12],'parent_checks',len(p),obs)
    print('RESULT',f.split('/')[-1],'universe',r['universe'],'examined',r['examined'],'reddened_non_main_count',r['reddened_non_main_count'],'of which parent1 has zero check-runs',e,'| merges with zero check-runs counted examined',sum(not i['merge_checks'] for i in r['items']),'not_reached',len(r['not_reached']))
