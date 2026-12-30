"""finmut.py <tree>: the joined head's own small repairs, each taken out in a copy, judged by the pin functions called directly."""
import json,os,shutil,subprocess,sys,tempfile
T=sys.argv[1]; P='custom_components/heatpump_optimizer/'
CALL='        _LOGGER.info("The buffer tank volume changed; the learned buffer cooling rate starts again")'
A='    if _anchor_moved(stored, BUFFER_VOLUME_ANCHOR_KEY, _buffer_volume_anchor(params)):\n'+CALL
M=[('null',None,None,None),
('owner-set rate dropped again','thermal_learning',A,A.replace('_buffer_volume_anchor(params))','_buffer_volume_anchor(params), stored.get("buffer_cooling_samples"))')),
('changed volume no longer resets','thermal_learning',A,A.replace('if _anchor','if False and _anchor')),
('feedback cap removed','pump_arbiter','for v in (_heat_ceiling_c(inp.config), _combi_heat_stop_c(inp)) if v is not None]','for v in (_heat_ceiling_c(inp.config),) if v is not None]'),
('metered: power meter ignored','thermal_learning','metered=(install := probe_install(self._ports.config())).measured_power or install.measured_heat','metered=probe_install(self._ports.config()).measured_heat'),
('metered: heat meter ignored','thermal_learning','metered=(install := probe_install(self._ports.config())).measured_power or install.measured_heat','metered=probe_install(self._ports.config()).measured_power')]
d=tempfile.mkdtemp(); c=d+'/t'; shutil.copytree(T,c,symlinks=True,ignore=shutil.ignore_patterns('.git','__pycache__'))
env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':f'{c}/tests:{c}/tests/hastub'}
for n,f,a,b in M:
    if f:
        q=f'{c}/{P}{f}.py'; s=open(q).read()
        if s.count(a)!=1: print(n,'NOT APPLIED',s.count(a)); continue
        open(q,'w').write(s.replace(a,b))
    r=subprocess.run([sys.executable,'tests/guard_pins.py'],cwd=c,capture_output=True,text=True,env=env); o=(r.stdout+r.stderr).splitlines()
    print('==',n,'rc',r.returncode,[x.strip()[:170] for x in o if x.lstrip().startswith('FAIL')][:4],[x for x in o if x.strip()][-1][:150],flush=True)
    if f: open(q,'w').write(s)
shutil.rmtree(d)
