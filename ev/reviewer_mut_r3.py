# reviewer's targeted mutants of the round-3 delta: one edit per mutant in a copy of the head, arch_score --stored, restore
import subprocess,sys,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path(sys.argv[1]); f='tools/audit/archscore/metrics/common.py'
ms=[('NULL',None,None),
('bound_drop_scalar (the r2 block restored)','r = frozenset(filter(_reaches_hub, r))','continue'),
('bound_no_filter (cost arm: changes what is followed)','r = frozenset(filter(_reaches_hub, r))','pass'),
('reach_elem','if r[0] in ("elem", "inst"):','if r[0] == "inst":'),
('reach_inst','if r[0] in ("elem", "inst"):','if r[0] == "elem":'),
('reach_coord','return r == COORD or (r[0] == "obj"','return (r[0] == "obj"'),
('fold_items_only','"reduce": 2, "accumulate": 2}','"accumulate": 2}'),
('fold_accumulate','"reduce": 2, "accumulate": 2}','"reduce": 2}'),
('fold_feedback','if n == 2:','if False:'),
('key_arm','n := 1 if at == "key" else _DRAWN.get(name)','n := _DRAWN.get(name)'),
('receiver','receiver = [call.func.value] if isinstance(call.func, ast.Attribute) else []','receiver = []'),
('args_kw','if "args" in named:','if False:'),
('kwargs_kw','if "kwargs" in named else call.keywords','if False else call.keywords'),
('splatted','elif name in _SPLATTED:','elif False:'),
('zipped','elif name in _ZIPPED:','elif False:'),
('drawn_hub_is_no_container','if any(r[0] == "obj" and _reaches_hub(r) for r in roles):','if False:'),
('callable_object','r = ("fn", q, r)','pass'),
('getattr_default','if len(e.args) > 2:','if False:'),
('name_by_attr','or getattr(call.func, "attr", "")',' or ""'),
('scalar_field_store','for attr in stores.get(p, ())}\n        return frozenset({("inst"','for attr in stores.get(p, ()) if not is_scalar(next((n.annotation for n in self.pkg.classes[cls_key].node.body if isinstance(n, ast.AnnAssign) and getattr(n.target, "id", 0) == attr), None))}\n        return frozenset({("inst"')]
def lane(i):
    out=[]; W=S/f'm{i}'; p=W/f
    for n,o,r in ms[i::2]:
        s=p.read_text()
        if o and s.count(o)!=1: out.append(f'BADSPEC {n} count={s.count(o)}'); print(out[-1]); continue
        try:
            p.write_text(s+'\n' if o is None else s.replace(o,r))
            try: q=subprocess.run(['python3','tests/arch_score.py','--stored'],cwd=W,env={**os.environ,'PYTHONPATH':'tests/hastub','PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True,timeout=150); rc=q.returncode; t=q.stdout+q.stderr
            except subprocess.TimeoutExpired: rc='timeout'; t=''
        finally: p.write_text(s)
        w=[l.strip()[:200] for l in t.splitlines() if l.strip().startswith('FAIL') or 'Error:' in l][:1]
        l=('SURVIVED ' if rc==0 else 'KILLED ')+n+('' if rc==0 else f'   <- rc={rc} {w}'); print(l,flush=True); out.append(l)
    return out
with ThreadPoolExecutor(2) as ex: r=[l for ls in ex.map(lane,range(2)) for l in ls]
print('RESULT mutants',sum(l.startswith('KILLED') for l in r),'killed',sum(l.startswith('SURVIVED') for l in r),'survived (NULL included)',[l for l in r if l.startswith('BAD')])
