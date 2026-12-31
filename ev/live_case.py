"""The live round-13 roster, one plausible week on: the whole item moved to the group that holds its comment half, then that half implemented. Real operations, no text written by hand."""
import sys, json, copy, subprocess
sys.path.insert(0,'tools/audit/seat'); import roster_lib as R, roster_edit as E
raw=json.load(open(sys.argv[1])); by={g['group']:g for g in raw['groups']}
T='round12 register D5-s3-04'; B='R12-TEXT-comments-production'
for g in raw['groups']:
    for i,c in enumerate(g.get('carry') or []):
        if isinstance(c,str) and 'D5-s3-04' in c: print('holds it:',g['group'],i,g['resume']['stage'],repr(c[:170]))
src=next((g['group'] for g in raw['groups'] if g['group']!=B and T in (g.get('carry') or [])),None); print('bare text at',src)
if not src: src='R13-SRC'; raw['groups'].append({'group':src,'files':['tools/audit/seat'],'carry':[T],'resume':{'stage':'in-progress'}})
G={g['group']:g for g in raw['groups']}
def sha(files): return subprocess.run(['git','log','-1','--format=%h','--abbrev=10','origin/main','--',*files],capture_output=True,text=True).stdout.strip()
for n in (src,B):
    g=G[n]
    for i,c in enumerate(list(g['carry'])):
        if c==T and n==src: E.op_mark_carry(raw,n,str(i),None,'moved',B)
        elif R.carry_mark(c) is None: E.op_mark_carry(raw,n,str(i),None,'implemented',sha(g['files']))
    if not any((R.carry_mark(c) or ('',))[0]=='implemented' for c in g['carry']): E.op_record_commit(raw,n,sha(g['files']))
for n in (src,B): G[n]['resume']['stage']='done'
R.derive_done(raw,'.','wave-r13-groups.json')
for n in (src,B): print(n,'reads',G[n]['resume']['stage'],G[n].get(R.UNPROVEN))
print('copies of the whole item left anywhere, unmarked:',sum(R.carry_text(str(c))==T and not R.carry_mark(c) for g in raw['groups'] for c in g.get('carry') or []))
