# reviewer's targeted mutant driver: one edit per mutant in a detached worktree at the head, arch_score --stored, restore
import json,subprocess,sys,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path(sys.argv[1]); C='tools/audit/archscore/counters.py'
ms=[('NULL',C,None,None)]+[m for m in json.load(open(S/'spec.json')) if m[0]!='c7_operator_setitem']
ms.append(['c7_operator_setitem',C,'f.value.id == "operator" and x.args:\n                skip.add','False:\n                skip.add'])
def lane(i):
    out=[]; W=S/f'w{i}'
    for n,f,o,r in ms[i::3]:
        p=W/f; s=p.read_text()
        if n!='NULL': assert s.count(o)==1,n
        try:
            p.write_text(s+'\n' if n=='NULL' else s.replace(o,r))
            q=subprocess.run(['python3','tests/arch_score.py','--stored'],cwd=W,env={**os.environ,'PYTHONPATH':'tests/hastub'},capture_output=True,text=True,timeout=100)
        finally: p.write_text(s)
        w=[l.strip()[:170] for l in (q.stdout+q.stderr).splitlines() if l.strip().startswith('FAIL') or 'Error:' in l][:1]
        out.append(('SURVIVED ' if q.returncode==0 else 'KILLED ')+n+('' if q.returncode==0 else f'   <- {w}'))
    return out
with ThreadPoolExecutor(3) as ex:
    for l in ex.map(lane,range(3)): print('\n'.join(l),flush=True)
