"""The rule forced on a roster by reading it as round 13: groups that read done, and an independent strict check of each."""
import sys, json, os, tempfile
sys.path.insert(0,'tools/audit/seat'); import roster_lib as R
raw=json.load(open(sys.argv[1])); G={g['group']:g for g in raw['groups']}
d=tempfile.mkdtemp(); p=d+'/wave-r13-groups.json'; json.dump(raw,open(p,'w')); r=R.load_roster_file(p)
done=[g['group'] for g in r['groups'] if (g.get('resume')or{}).get('stage') in R.DONE_STAGES]
def rest(t,to,seen):
    if to in seen or to not in G: return True
    cp=[c for c in G[to].get('carry')or[] if R.carry_text(c)==t or R.carry_text(c).endswith(': '+t)]
    ks=[R.carry_mark(c) for c in cp]
    if any(k and k[0]=='implemented' for k in ks): return False
    return not cp or any(rest(t,k[1],seen|{to}) if k and k[0]=='moved' else (not k and not R.carry_receivable(G[to])) for k in ks)
bad=[(g,i) for g in done for i,c in enumerate(G[g].get('carry')or[]) if not R.carry_mark(c) or R.carry_mark(c)[0]=='moved' and rest(R.carry_text(c),R.carry_mark(c)[1],{g})]
print(os.path.basename(sys.argv[1]),'forced: done',len(done),'of',sum((g.get('resume')or{}).get('stage') in R.DONE_STAGES for g in G.values()),'| done with a remaining carry:',bad)
print('  done:',' '.join(sorted(done)))
