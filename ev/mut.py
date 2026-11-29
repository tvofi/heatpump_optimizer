import subprocess, sys, os
WT=os.path.expanduser("~/wt"); P="custom_components/heatpump_optimizer/"
M=[
("M1 save_held failure logged False (no error)", P+"store.py",
 'log_held(owner, key, True, "Could not persist %s: %s", what, err, exc_info=err)',
 'log_held(owner, key, False)'),
("M2b update latch keyed on coordinator", P+"coordinator.py",
 'log_held(coord.entry, _UPDATE_FAILED, True,', 'log_held(coord, _UPDATE_FAILED, True,'),
("M4 set_away refusal predicate off", P+"services.py",
 'if not away_mode.clears_return_time(raw) and away_mode.parse_return_time(raw) is None:',
 'if False:'),
("M5 publish_config edits in place", P+"coordinator.py",
 'coord._ctx = replace(self, _opt_config=replace(self._opt_config, **fields))',
 'object.__setattr__(self, "_opt_config", self._opt_config) or [setattr(self._opt_config, k, v) for k, v in fields.items()]'),
("M6 arbiter_inputs drops live opt_config", P+"coordinator.py",
 '            opt_config=ctx._opt_config,\n', '            opt_config=None,\n'),
("R1 resolution drops frost_off from wiring", P+"early_cutoff.py",
 'held.wiring = CutoffInputs(inputs, boosts, frost_off)', 'held.wiring = CutoffInputs(inputs, boosts)'),
]
only=sys.argv[1:]
env=dict(os.environ, PYTHONPATH="tests/hastub")
for name,f,old,new in M:
    if only and not any(name.startswith(o) for o in only): continue
    path=os.path.join(WT,f); src=open(path).read()
    n=src.count(old)
    if n!=1: print(f"{name}: anchor count {n} SKIP"); continue
    open(path,"w").write(src.replace(old,new))
    try:
        r=subprocess.run([sys.executable,"tests/features_surface.py"],cwd=WT,env=env,capture_output=True,text=True,timeout=200)
        out=r.stdout+r.stderr
        fails=[l for l in out.splitlines() if l.lstrip().startswith("FAIL")]
        last=[l for l in out.splitlines() if l.strip()][-1:] 
        print(f"{name}: rc={r.returncode} {last} fails={len(fails)}")
        for l in fails: print("   ",l[:200])
    finally:
        subprocess.run(["git","checkout","--",f],cwd=WT)
r=subprocess.run(["git","status","--porcelain"],cwd=WT,capture_output=True,text=True); print("clean:",repr(r.stdout))
