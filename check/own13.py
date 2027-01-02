# the pace of round 13 measured on its real roster: what the code counts as merged, and the closing date that follows
import sys, json, os, copy, datetime as dt
sys.path.insert(0,'tools/plan'); sys.path.insert(0,'tools/audit/seat')
import replan as R
D=json.load(open('tools/plan/durations.json')); W=D['closing']['13']['size_weights']
ro=json.load(open(sys.argv[1])); G=R.groups_of(ro)
al=copy.deepcopy(ro)
for g in R.groups_of(al).values():
    if g['resume']['stage']=='carries-open': g['resume']['stage']='done'
a,z=dt.datetime(2026,12,1),dt.datetime(2027,1,3)
print('carries-open with a commit',sum(g['resume']['stage']=='carries-open' and bool(g['resume'].get('commit')) for g in G.values()))
print('counted by merged_weight',R.merged_weight('.',ro,W,a,z),'| with merged-but-carrying groups',R.merged_weight('.',al,W,a,z))
for n,g in sorted(G.items()):
    if g['resume'].get('commit'): print('  ',n,g['size'],g['resume']['stage'],g['resume']['commit'][:10],R._git('.','log','-1','--format=%cI',g['resume']['commit']).stdout.strip())
