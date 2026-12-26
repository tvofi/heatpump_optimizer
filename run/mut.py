"""Six reviewer mutants of the group's own lines, each on a copy, the power-switch section only (everything the section needs above it)."""
import os,shutil,subprocess as s,sys,re,time
H=os.path.expanduser("~"); src=open(H+"/wt/custom_components/heatpump_optimizer/off_restore.py").read()
M={"null":("",""),
"unwatch never keeps":("lambda: _unwatch(held, owed=True)","lambda: _unwatch(held)"),
"setup does not end the old listener":("    _unwatch(held)  # what the last run left listening\n",""),
"one try":("for _try in range(2):","for _try in range(1):"),
"run's task":("entry.async_create_task(hass, async_disarm(hass, entry, key))","entry.runtime_data.tasks.spawn(async_disarm(hass, entry, key))"),
"arm ignores closing":("if key in held.busy or not await may_write(hass, entry):","if key in held.busy:"),
"let go leaves listener":("                        _PLAIN_NAMES[\"pump_arbiter_supply\"], STOP_WAIT_S)\n    _unwatch(held)\n","                        _PLAIN_NAMES[\"pump_arbiter_supply\"], STOP_WAIT_S)\n"),
"no wait bound":("async with asyncio.timeout(STOP_WAIT_S):","async with asyncio.timeout(None):")}
names=list(M); k=int(sys.argv[1])
for name in names[k::4]:
    a,b=M[name]; assert not a or src.count(a)==1,(name,src.count(a))
    d=f"{H}/m{k}"; shutil.rmtree(d,ignore_errors=True); shutil.copytree(H+"/wt",d,ignore=shutil.ignore_patterns(".git","node_modules","mutation_ledger"),symlinks=True)
    open(d+"/custom_components/heatpump_optimizer/off_restore.py","w").write(src.replace(a,b) if a else src)
    t=time.time()
    try: r=s.run([sys.executable,"tests/features_actuation.py"],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True,timeout=900); o=r.stdout+r.stderr; rc=r.returncode
    except s.TimeoutExpired: o="";rc="timeout"
    bad=[l[:150] for l in o.splitlines() if re.match(r"\s*(FAIL|✗|not ok)",l)]
    print(name,"| rc",rc,"|",round(time.time()-t),"s |",len(bad),"failed:",bad[:3],flush=True)
    shutil.rmtree(d,ignore_errors=True)
