import subprocess, sys, os, concurrent.futures as F, shutil
M=[ # name, file, old, new, script
("wiring:"+k,"entry_config.py",f"    const.{k}:",f"    'zz_{k}':","features_inputs") for k in ("CONF_DHW_COMBI_TANK_ENABLED","CONF_DHW_COMBI_TANK_TYPE","CONF_BUFFER_TANK_VOLUME","CONF_ROOM_SOURCE_A_KIND","CONF_ROOM_SOURCE_A_ZONE")]
M+=[("spread->finite_float","entry_config.py","DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K, _nonzero_number","DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K, finite_float","features_model"),
("clock now_fn()","hybrid_source.py","now=now_fn)","now=now_fn())","features_model"),
("switch_reads_on ==on","supply_hold.py","    return None if state is None else parse_bool(state)",'    return None if state is None else state == "on"',"block_duty"),
("_OneOf no isinstance","entry_config.py","isinstance(value, str) and value in self.allowed","value in self.allowed","features_inputs"),
("_held_for parse->main's rule","supply_hold.py","parsed = None if state is None else parse_bool(state)",'parsed = None if state in (None, "unknown", "unavailable") else state != "off"',"block_duty"),
]
H=os.environ["HOME"]
def run(a):
    i,(n,f,o,w,s)=a; d=f"{H}/mut/{i}"
    subprocess.run(["git","-C","<repo>","worktree","add","-q","--detach",d,"bc7a794f"],check=True)
    p=f"{d}/custom_components/heatpump_optimizer/{f}"; t=open(p).read(); c=t.count(o)
    if c<1: return f"NOSITE {n}"
    open(p,"w").write(t.replace(o,w,1))
    r=subprocess.run([sys.executable,f"tests/{s}.py"],cwd=d,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":"tests/hastub"})
    fails=[l.strip()[:150] for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l or "Error" in l]
    subprocess.run(["git","-C","<repo>","worktree","remove","--force",d])
    return f"{'KILLED' if r.returncode else 'SURVIVED'} {n} by {s} sites={c} {fails[:2]}"
with F.ThreadPoolExecutor(3) as x:
    for l in x.map(run,enumerate(M)): print(l,flush=True)
