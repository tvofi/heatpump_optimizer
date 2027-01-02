import os,subprocess,sys,shutil
S=os.environ['S']; H=S+'/head'; P='custom_components/heatpump_optimizer/'
M=[("noop","plan_echo.py","ECHO_ROWS = 24","ECHO_ROWS = 24 "),
("M1 a step that is not the walk no longer restarts","plan_echo.py","min(abs(moved), abs(moved - walked)) >","abs(moved - walked) >"),
("M2 full draws asked with room no longer count","plan_echo.py","(drawn_kw >= ECHO_FULL * max_kw and asked_kw >= ECHO_ROOM * max_kw)","drawn_kw >= ECHO_FULL * max_kw"),
("M3 the scatter band is dropped","plan_echo.py","return max(floor, 3.0 * math.sqrt(self.spread / (2 * ECHO_ROWS)))","return floor"),
("M4 a void finding keeps reseeded","plan_echo.py","            self._restart()\n            self.reseeded = False","            self._restart()"),
("M5 the rise is priced at the tank without a meter too","external_heat.py","tank if metered else \"room\"","tank"),
("M6 the element heat ignores the part load","thermal_model.py","power_kw + float(added_power_for_heat_per_cop_kw(self.params, power_kw, element_kw / cop, cop))","power_kw + float(element_kw / cop)"),
("M7 the last scale is not kept after a fold","thermal_learning.py","        self.measured_cop.echo.last = math.log(self.cop_scale)\n",""),
("M8 the watch is not stored","accuracy.py",", **self.echo.as_dict()}","}"),
]
def one(k):
    n,f,a,b=M[k]; d=f"{S}/mut{k}"; shutil.rmtree(d,ignore_errors=True); shutil.copytree(H+'/custom_components',d+'/custom_components',ignore=shutil.ignore_patterns('__pycache__'))
    p=d+'/'+P+f; t=open(p).read(); assert t.count(a)==1,(n,t.count(a)); open(p,'w').write(t.replace(a,b))
    shutil.copytree(H+'/tests',d+'/tests',ignore=shutil.ignore_patterns('__pycache__','golden','mutation_ledger*','replay','*ledger*'))
    e={**os.environ,'PYTHONPATH':f"{d}/custom_components:{d}/tests:{d}/tests/hastub"}
    r=subprocess.run([sys.executable,S+'/p/sec_head.py'],cwd=d,env=e,capture_output=True,text=True)
    bad=[l for l in r.stdout.split('\n') if 'FAIL' in l][:2]
    print(n,'rc',r.returncode,[x.strip()[:130] for x in bad] or r.stderr.strip()[-200:],flush=True); shutil.rmtree(d)
for k in map(int,sys.argv[1:]): one(k)
