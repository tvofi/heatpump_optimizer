# reviewer's targeted mutant driver, round 2: one edit per mutant in a detached worktree at the head, arch_score --stored, restore
import subprocess,sys,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path(sys.argv[1]); M='tools/audit/archscore/metrics/'
ms=[('NULL',M+'common.py',None,None),
('common_get_values',M+'common.py','if last in ("get", "pop", "setdefault"):','if False:'),
('common_next_default',M+'common.py','elif last in ("next", "anext"):','elif False:'),
('common_cm_return',M+'common.py','out |= EMPTY if is_cm else r','out |= r'),
('common_role_class_inst',M+'common.py','r[1] if r[0] in ("self", "inst") else None\n\n    def _returns','r[1] if r[0] == "self" else None\n\n    def _returns'),
('common_shadow',M+'common.py','child = {k: v for k, v in env.items() if k not in params}','child = dict(env)'),
('c7_operator_setitem',M+'common.py','"operator.setitem": "__setitem__", ',''),
('layering_read_names',M+'layering.py','if any(x != "_" and x in read for x in names):','if False:'),
('layering_bound_walker',M+'layering.py','                names.append(target.id)','                pass'),
('payload_boolop',M+'untyped_payload_keys.py','if isinstance(e, ast.BoolOp) and isinstance(e.op, ast.Or):','if False:'),
('payload_fromkeys',M+'untyped_payload_keys.py','and f.value.id == "dict" and f.attr == "fromkeys":','and False:'),
('payload_bound_dyn',M+'untyped_payload_keys.py','                return keys, dyn\n        return {}, {where}','                return keys, dyn\n        return {}, set()'),
('family_single_mention',M+'family_splits.py','if len(mentions) != 1 or id(mentions[0]) not in direct:','if id(mentions[0]) not in direct:'),
('family_direct_only',M+'family_splits.py','if len(mentions) != 1 or id(mentions[0]) not in direct:','if len(mentions) != 1:'),
('family_elsewhere',M+'family_splits.py','    _refuse_written_elsewhere(p.parent)\n','    pass\n'),
('event_inst',M+'hub_solve_writes.py','elif r[0] == "inst":','elif False:')]
def lane(i):
    out=[]; W=S/f'w{i}'
    for n,f,o,r in ms[i::4]:
        p=W/f; s=p.read_text()
        if n!='NULL' and s.count(o)!=1: out.append(f'BADSPEC {n} count={s.count(o)}'); continue
        try:
            p.write_text(s+'\n' if n=='NULL' else s.replace(o,r))
            q=subprocess.run(['python3','tests/arch_score.py','--stored'],cwd=W,env={**os.environ,'PYTHONPATH':'tests/hastub'},capture_output=True,text=True,timeout=900)
        finally: p.write_text(s)
        w=[l.strip()[:170] for l in (q.stdout+q.stderr).splitlines() if l.strip().startswith('FAIL') or 'Error:' in l][:1]
        l=('SURVIVED ' if q.returncode==0 else 'KILLED ')+n+('' if q.returncode==0 else f'   <- {w}'); print(l,flush=True)
        out.append(l)
    return out
with ThreadPoolExecutor(4) as ex: r=[l for ls in ex.map(lane,range(4)) for l in ls]
print('RESULT mutants',sum(l.startswith('KILLED') for l in r),'killed',sum(l.startswith('SURVIVED') for l in r),'survived (NULL included)',[l for l in r if l.startswith('BAD')])
