# Reviewer-built targeted mutants: revert one mechanism in a copy of the head tree, run the committed check.
import subprocess,shutil,sys,os,re,tempfile,time,concurrent.futures as cf
P='custom_components/heatpump_optimizer';K='tools/audit/classes/'
CR=lambda *c:['tests/class_ratchet.py',*c]
EN=['-I','tools/audit/enumerate.py','--self-test'];PR=['-I','tools/audit/product_reads.py','--self-test']
def run(j):
    name,src,cmd,edits=j
    d=tempfile.mkdtemp(prefix='mut-');t=d+'/t'
    try:
        subprocess.run(['git','clone','-q','--shared','--no-checkout','/home/user/heatpump_optimizer',t],check=True)
        subprocess.run(['git','-C',t,'checkout','-q','--detach',src],check=True)
        for f,a,b in edits:
            s=open(f'{t}/{f}').read()
            if a is None: s=s+b
            else:
                if a not in s: return f'{name}: ANCHOR-MISSING {f}: {a[:50]}'
                s=s.replace(a,b,1)
            open(f'{t}/{f}','w').write(s)
        r=subprocess.run([sys.executable,*cmd],cwd=t,capture_output=True,text=True,timeout=150,env=dict(os.environ,PYTHONPATH='tests/hastub'))
        keep=[l for l in (r.stdout+r.stderr).splitlines() if re.match(r'\s*(FAIL|ok   |SELF-TEST|RESULT classes)',l) or 'arm' in l[:12]][:5]
        return f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} | "+' | '.join(x.strip()[:130] for x in keep)
    except Exception as e: return f'{name}: ERROR {e!r}'
    finally: shutil.rmtree(d,ignore_errors=True)
H='f446f34269da02ce487dd7f3a4bf68b77e5f7ac3';B='c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00'
LAM='''

async def reviewer_new_write(self, hass, now, target):
    await self._wd.command(target, lambda: None, lambda hz: hass.services.async_call("number", "set_value", {"entity_id": self.e, "value": hz}, blocking=True))
    self._reviewer_last = now
'''
OBJ='''

class ReviewerSwitch:
    async def _send(self, eid):
        await self._hass.services.async_call("switch", "turn_on", {"entity_id": eid})

class ReviewerGuard:
    async def drive(self, eid):
        await self.switch._send(eid)
        self.memo = True
'''
DIR='''

async def reviewer_direct(self, hass, eid):
    await hass.services.async_call("switch", "turn_on", {"entity_id": eid})
    self.memo = True
'''
F=P+'/freq_control.py'
J=[
('PLANT P11 new lambda-wrapped write @base',B,CR('P11'),[(F,None,LAM)]),
('PLANT P11 new lambda-wrapped write @head',H,CR('P11'),[(F,None,LAM)]),
('PLANT P11 new write through a held object @base',B,CR('P11'),[(F,None,OBJ)]),
('PLANT P11 new write through a held object @head',H,CR('P11'),[(F,None,OBJ)]),
('PLANT P11 new direct write @base (control)',B,CR('P11'),[(F,None,DIR)]),
('PLANT P11 new direct write @head (control)',H,CR('P11'),[(F,None,DIR)]),
('NULL class_ratchet @head',H,CR('P11','N-step-grid','N-leaf-imports-solver'),[]),
('M ratchet.count rc guard',H,CR(),[(K+'ratchet.py','    if rc != 0:\n        return None, [], f"EXIT {rc}\\n{out}"\n','')]),
('M ratchet.self_test null rc',H,CR(),[(K+'ratchet.py','    if rc != 0:\n        bad.append(f"{cid}: null control exited {rc}")\n    elif','    if')]),
('M step_grid returncode guard',H,CR('N-step-grid'),[(K+'n_step_grid.py','if res.returncode != 0:','if False:')]),
('M step_grid lambda taint',H,CR('N-step-grid'),[(K+'n_step_grid.py','if has_snapped_arg:','if False:')]),
('M leaf import_errors exit',H,CR('N-leaf-imports-solver'),[(K+'n_leaf_imports_solver.py','    if errors:\n        print(f"FAIL','    if False:\n        print(f"FAIL')]),
('M p11 delivers_to',H,CR('P11'),[(K+'p11_write_record.py',r'|\bdelivers_to\(','')]),
('M p11 read-only domains',H,CR('P11'),[(K+'p11_write_record.py','READ_ONLY_DOMAINS = {"weather"}','READ_ONLY_DOMAINS = set()')]),
('M staleness one key',H,CR('N-staleness'),[(K+'n_staleness.py','"CONF_COP_ENTITY": INF, ','')]),
('M uncleared AnnAssign/attr',H,CR('N-uncleared-issue'),[(K+'n_uncleared_issue.py','    if isinstance(node, ast.Attribute):','    if False:')]),
('M stale_step plan_step_index',H,CR('N-stale-step-actuation'),[(K+'n_stale_step_actuation.py','"plan_step_index", ','')]),
('M enumerate sections',H,EN,[('tools/audit/enumerate.py','            for sbody in (body.get("sections") or {}).values():\n                out += [f"{kfield} {step}.{k}" for k in (sbody.get("data") or {})]\n','')]),
('M enumerate d1solve refuse',H,EN,[('tools/audit/enumerate.py','    if not found:\n        raise Refuse(\n            f"coordinator.py has no','    if False:\n        raise Refuse(\n            f"coordinator.py has no')]),
('M product_reads HOLD store',H,PR,[('tools/audit/product_reads.py',', "store", "log_latch"',', "log_latch"')]),
('M order: unload-order shape off',H,CR('N-order-coupling'),[(K+'n_order_coupling.py','    if not fn.name.startswith("async_unload"):','    if True:')]),
('M order: cancel-no-await shape off',H,CR('N-order-coupling'),[(K+'n_order_coupling.py','    if not fn.name.startswith("async_shutdown"):','    if True:')]),
('M order: eager-task shape off',H,CR('N-order-coupling'),[(K+'n_order_coupling.py','    if not mod_dicts:','    if True:')]),
('M record: mutate-before-send off',H,CR('N-record-before-send'),[(K+'n_record_before_send.py','    if not all_send_lines:','    if True:')]),
('M restore: release-guard shape off',H,CR('N-restore-race'),[(K+'n_restore_race.py','if fn.name.startswith("_async_load_"):','if False:')]),
('M restore: note shape off',H,CR('N-restore-race'),[(K+'n_restore_race.py','if fn.name.startswith("async_note_") and not locked:','if False:')]),
('M unbudgeted: guard off',H,CR('N-unbudgeted-background'),[(K+'n_unbudgeted_background.py','            if _is_guarded(fn):','            if False:')]),
]
i,n=map(int,sys.argv[1:3])
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(run,J[i:n]): print(r,flush=True)
