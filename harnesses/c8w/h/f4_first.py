# selftest_wiring.py.md: "Runs first among the seat steps of instrument-self-tests".
import re
d=open('tools/audit/seat/instruments/selftest_wiring.py.md').read()
claims=int('Runs first among the seat steps' in ' '.join(d.split()))
L=open('.github/workflows/governance.yml').read().split('\n')
i=L.index('  instrument-self-tests:')
j=next(n for n in range(i+1,len(L)) if re.match(r'^  [a-z][\w-]*:$',L[n]))
steps=[];cur=None
for n in range(i,j):
    if re.match(r'^\s+- name:',L[n]): cur=[n,L[n].split('name:',1)[1].strip(),[]];steps.append(cur)
    elif cur and not L[n].strip().startswith('#'): cur[2]+=re.findall(r'tools/audit/seat/[\w.-]+\.(?:py|sh)',L[n])
seat=[s for s in steps if s[2]]
pos=next(k for k,s in enumerate(seat) if any('selftest_wiring.py' in t for t in s[2]))
print(f"SEAT_STEPS={len(seat)} WIRING_POS={pos+1} CLAIMS_FIRST={claims} MISMATCH={int(claims and pos!=0)} IN_JOB={int(pos>=0)}")
