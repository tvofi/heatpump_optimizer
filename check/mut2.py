import subprocess, sys, shutil, tempfile, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path.cwd()
M=[('page post-closure keeps its dates','tools/audit/seat/plan_page.py','"groups": {k: {**g, "start": None, "finish": None} if k in post else g','"groups": {k: g'),
('page post_closure_finish kept','tools/audit/seat/plan_page.py','"summary": {**plan["summary"], "post_closure_finish": None},','"summary": plan["summary"],'),
('page work-list row from wrong date','tools/audit/seat/plan_page.py','_t(c["work_list_at"]) - _t(plan','_t(c["at"]) - _t(plan'),
('page after carries','tools/audit/seat/plan_page.py',"{f['after_carries']} follow-ups","{f['merged_carries']} follow-ups"),
('gantt no-date line','tools/audit/seat/sweep_gantt.py','    if not c:\n        out.append','    if False:\n        out.append'),
('gantt seed','tools/audit/seat/sweep_gantt.py','    if c and not base["summary"]["closure"]:','    if False:')]
def one(m):
    n,f,o,w=m; src=(root/f).read_text()
    if src.count(o)!=1: return n,'ANCHOR',src.count(o)
    t=Path(tempfile.mkdtemp()); subprocess.run(['git','worktree','add','-q','--detach',str(t/'w'),'HEAD'],check=True)
    (t/'w'/f).write_text(src.replace(o,w))
    r=subprocess.run([sys.executable,f,'--self-test'],cwd=t/'w',capture_output=True,text=True)
    subprocess.run(['git','worktree','remove','--force',str(t/'w')])
    return n,'killed' if r.returncode else 'SURVIVED'
with ThreadPoolExecutor(2) as e:
    for r in e.map(one,M): print(*r,flush=True)
