"""v02_policy_gate.py (D11-s3-02). METRIC: `raise Stop` statements of Train.policy_gate whose line is never executed while
merge_train.py --self-test runs (sys.monitoring LINE events on that code object); a refusal no arm executes cannot be pinned.
RUN: $HOME/venv-ci/bin/python3 v02_policy_gate.py CLONE  (clone at the baseline; sandboxed). NULL: the self-test's own rc 0 and the executed refusals.
Counts events in the self-test's own process; the function is driven in-process."""
import ast
from common import *
c=sys.argv[1]; reset(c); P='tools/audit/seat/merge_train.py'
src=open(f'{c}/{P}').read(); fn=next(n for n in ast.walk(ast.parse(src)) if isinstance(n,ast.FunctionDef) and n.name=='policy_gate')
ref=[(n.lineno,n.end_lineno) for n in ast.walk(fn) if isinstance(n,ast.Raise) and n.exc is not None]
W=f'''
import sys,runpy,atexit,os
M=sys.monitoring; hit=set(); M.use_tool_id(3,"v02")
def line(code,l):
    if code.co_name=="policy_gate": hit.add(l)
    else: return M.DISABLE
M.register_callback(3,M.events.LINE,line); M.set_events(3,M.events.LINE)
atexit.register(lambda: print("HITS",*sorted(hit),flush=True))
sys.argv=["{P}","--self-test"]; sys.path[0]="tools/audit/seat"; runpy.run_path("{P}",run_name="__main__")
'''
q=sbx(c,1800,'python3','-c',W); h={int(x) for l in q.stdout.split('\n') if l.startswith('HITS') for x in l.split()[1:]}
print('self-test rc',q.returncode,'lines hit',len(h)); 
if not h: print(q.stdout[-600:],q.stderr[-600:])
for a,b in ref: print('refusal line',a,'executed' if h&set(range(a,b+1)) else 'NEVER EXECUTED',src.split(chr(10))[a-1].strip()[:110])
print(f'RESULT refusals={len(ref)} count'); print(f'RESULT never_executed={sum(not h&set(range(a,b+1)) for a,b in ref) if h else "unread"} count'); tail()
