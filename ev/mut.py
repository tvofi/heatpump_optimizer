# Reviewer-built: plant a regression per class in a COPY of the package, run the head enumerator, read its count.
import subprocess,shutil,sys,os,re,tempfile,concurrent.futures as cf
W='/root/wt';P='custom_components/heatpump_optimizer'
def run(name,script,key,edits,args=()):
    d=tempfile.mkdtemp(prefix='mut-');t=d+'/t'
    shutil.copytree(W,t,ignore=shutil.ignore_patterns('.git','node_modules'),symlinks=True)
    for f,a,b in edits:
        s=open(f'{t}/{f}').read()
        if s.count(a)<1: shutil.rmtree(d); return f'{name}: ANCHOR-MISSING {f}'
        open(f'{t}/{f}','w').write(s.replace(a,b,1))
    r=subprocess.run([sys.executable,f'tools/audit/classes/{script}',*args],cwd=t,capture_output=True,text=True,env=dict(os.environ,PYTHONPATH='tests/hastub'))
    m=re.search(rf'\b{key}=(\S+)',r.stdout)
    shutil.rmtree(d);return f'{name}: rc={r.returncode} {key}={m and m.group(1)}'
C=P+'/coordinator.py'
J=[
('P11 null','p11_write_record.py','flagged',[]),
('P11 _command_frequency loses delivers_to (D16-s1-05 defect)','p11_write_record.py','flagged',[(C,' or not delivers_to(self.hass.states.get(entity_id)):  # a skipped',':  # a skipped')]),
('P11 circulation.command loses delivers_to','p11_write_record.py','flagged',[(P+'/circulation.py',' or not delivers_to(hass.states.get(entity_id))','')]),
('P11 pump_arbiter._write loses delivers_to','p11_write_record.py','flagged',[(P+'/pump_arbiter.py','entity is None or not delivers_to(state) or (','entity is None or (')]),
('budget null','n_unbudgeted_background.py','seams',[]),
('record null','n_record_before_send.py','seams',[]),
('order null','n_order_coupling.py','seams',[]),
('restore null','n_restore_race.py','seams',[]),
]
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(lambda j:run(*j),J): print(r)
