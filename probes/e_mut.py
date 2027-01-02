"""e_mut.py <tree> <k> <n>: every n-th mutant of the repaired lines, in the detached tree given; the two scripts that hold the new checks."""
import sys,subprocess,os
T,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); C=T+"/custom_components/heatpump_optimizer/"
S,D="features_surface.py","features_dhw.py"
M=[
("issues.py","if not (stands or store.keeps_document()):","if not stands:",S,"unread store's latch believed"),
("fault_hold.py","        latch.holding or utc_elapsed","        utc_elapsed",S,"hold not kept"),
("fault_hold.py","    latch.since = not_ahead(latch.since, now)\n","",S,"fault not yet held: one-sided"),
("pump_arbiter.py","held.dhw_since = not_ahead(held.dhw_since, now) or now","held.dhw_since = held.dhw_since or now",S,"hot-water stretch one-sided"),
("arbiter_record.py","cast(datetime, not_ahead(utc_shift(due, -wait), now))","utc_shift(due, -wait)",S,"retry one-sided"),
("disinfection.py","not_ahead(self._unreadable_since.get(owned), now) or now","self._unreadable_since.get(owned) or now",S,"lost switch one-sided"),
("coordinator.py","self._freq_last_write = not_ahead(self._freq_last_write, now := dt_util.now())","now = dt_util.now()",S,"frequency one-sided"),
("legionella.py","expired = utc_elapsed_seconds(now, cycle.bound(now, started))","expired = utc_elapsed_seconds(now, started)",D,"cycle bound one-sided"),
("legionella.py","cast(RunningCycle, self.cycle).bound(dt_util.now(), started))","started)",D,"held boost bound one-sided"),
("coordinator.py","(self._snapshot_ring.alarmed, self._snapshot_store)","(self._snapshot_ring.alarmed, self._learned.store)",S,"accuracy drift asks the wrong store"),
]
for i,(f,a,b,t,name) in enumerate(M):
    if i%n!=k: continue
    s=open(C+f).read()
    if s.count(a)!=1: print("NOMATCH",s.count(a),name,flush=True); continue
    open(C+f,"w").write(s.replace(a,b))
    try:
        p=subprocess.run([sys.executable,"tests/"+t],cwd=T,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True,timeout=1200)
        fails=[l.strip()[:170] for l in p.stdout.splitlines() if "FAIL" in l][:2]
        print("KILLED" if p.returncode else "SURVIVES",name,t,p.returncode,fails or p.stderr.strip()[-200:],flush=True)
    finally: open(C+f,"w").write(s)
