import subprocess,shutil,os,sys,tempfile
H=os.path.expanduser("~/wt")
M=[("M1 duty branch deleted","custom_components/heatpump_optimizer/duty_ledger.py","    if served is not None:\n        return served == \"dhw\"\n",""),
("M2 defrost/idle as dhw","custom_components/heatpump_optimizer/duty_ledger.py","        return served == \"dhw\"","        return served != \"space\""),
("M3 only dhw decides","custom_components/heatpump_optimizer/duty_ledger.py","    if served is not None:\n        return served == \"dhw\"","    if served == \"dhw\":\n        return True"),
("M4 climate above duty","custom_components/heatpump_optimizer/duty_ledger.py","    if served is not None:\n        return served == \"dhw\"\n    if climate is not None:\n        return climate\n","    if climate is not None:\n        return climate\n    if served is not None:\n        return served == \"dhw\"\n"),
("M5 _observe passes None","custom_components/heatpump_optimizer/pump_arbiter.py","pump_signals.read_duty(_reader(inp.hass, inp.config))[0],","None,"),
("M6 _observe passes stamp","custom_components/heatpump_optimizer/pump_arbiter.py","pump_signals.read_duty(_reader(inp.hass, inp.config))[0],","pump_signals.read_duty(_reader(inp.hass, inp.config))[1],"),
("M7 only space excluded false","custom_components/heatpump_optimizer/duty_ledger.py","    if served is not None:\n        return served == \"dhw\"","    if served in (\"dhw\", \"space\"):\n        return served == \"dhw\""),
]
for name,f,old,new in M:
    d=tempfile.mkdtemp(); 
    subprocess.run(f"cd {H} && git archive HEAD custom_components tests | tar -x -C {d}",shell=True,check=True)
    p=os.path.join(d,f); s=open(p).read(); assert s.count(old)==1,(name,s.count(old)); open(p,"w").write(s.replace(old,new))
    r=subprocess.run("PYTHONPATH=tests/hastub python3 tests/block_duty.py",shell=True,cwd=d,capture_output=True,text=True,env={**os.environ})
    last=[l for l in r.stdout.splitlines() if "CHECKS" in l]
    fails=[l.strip()[:110] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")][:3]
    print(name,"rc",r.returncode,last[-1:] ,fails); shutil.rmtree(d)
