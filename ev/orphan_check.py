"""Reviewer's check (built by the reviewer): rows r12_d14_gh_inputs.py reports orphaned=true whose handoff tip is an
ancestor of an open PR head (R9-ORPHAN-HANDOFF.md 5.1 juncture 2, second half), or whose topic IS an open PR's head ref.
The report's own live_open_heads supplies the heads."""
import json,subprocess,sys
r=json.load(open(sys.argv[1]))['rows']['N-orphaned-handoff']
heads=r['live_open_heads']
f=subprocess.run(['git','fetch','-q','origin',*[h['sha'] for h in heads]],capture_output=True,text=True); print('fetch rc',f.returncode)
reach={}
for h in heads:
    for s in subprocess.run(['git','rev-list',h['sha'],'^origin/main'],capture_output=True,text=True).stdout.split(): reach.setdefault(s,[]).append(h['pr'])
print('universe',r['universe'],'examined',r['examined'],'orphaned',r['orphaned_count'],'unknown',r['unknown_count'],'open_heads',len(heads))
false=byname=0; rest=[]
for i in r['items']:
    if i['orphaned'] is not True: continue
    live=reach.get(i['handoff_sha'],[]); same=[h['pr'] for h in heads if h['ref']==i['topic']]
    if live or same:
        false+=1; byname+=bool(same)
        print('FALSE-ORPHAN',i['topic'],i['handoff_sha'],'age_h',i['age_h'],'in open PR head',live,'open PR at that exact ref',same)
    else: rest.append(i['topic'])
print('RESULT orphaned=%d in_live_open_head_or_exact_ref=%d exact_ref=%d'%(r['orphaned_count'],false,byname))
print('NULL heads=[] -> 0 by construction; remaining',len(rest),rest)
print('unknown',[(i['topic'],i['has_handoff']) for i in r['items'] if i['orphaned'] is None])
