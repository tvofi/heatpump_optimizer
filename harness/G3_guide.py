# Guide completeness: links in INSTRUMENTS.md -> instruments/*.md existing; instruments/*.md -> target scripts existing; scripts with no guide entry
import re,os,subprocess
G='tools/audit/seat/INSTRUMENTS.md'
t=open(G).read()
links=re.findall(r'\]\((instruments/[^)]+)\)',t)
missing_md=[l for l in links if not os.path.exists('tools/audit/seat/'+l)]
mds=sorted(os.listdir('tools/audit/seat/instruments'))
unlinked_md=[m for m in mds if 'instruments/'+m not in links]
tracked=subprocess.run(['git','ls-files','tools/audit/seat','tools/audit'],capture_output=True,text=True).stdout.split()
scripts=[p for p in tracked if re.search(r'\.(py|sh)$',p) or '/shims/' in p or 'beatd_shims' in p]
# map md name -> script basename
mdnames={m[:-3] for m in mds}
noentry=[p for p in scripts if os.path.basename(p) not in mdnames and p.replace('tools/audit/seat/','').replace('/','_') not in mdnames and not re.search(r'_selftest\.py$',p)]
# md for which no script exists
allbase={os.path.basename(p) for p in subprocess.run(['git','ls-files'],capture_output=True,text=True).stdout.split()}
allrel={p.replace('tools/audit/seat/','').replace('/','_') for p in tracked}
orph=[m for m in mdnames if m not in allbase and m not in allrel]
print('links',len(links),'missing_md',missing_md)
print('unlinked_md',unlinked_md)
print('orphan_md(no file of that name)',orph)
seat_noentry=[p for p in noentry if p.startswith('tools/audit/seat/')]
print('seat scripts w/o guide entry',len(seat_noentry)); print('\n'.join(seat_noentry))
print(f'RESULT guide_missing_targets={len(missing_md)+len(orph)} seat_scripts_without_entry={len(seat_noentry)}')
