import subprocess,shutil,os,sys,concurrent.futures as cf
W=os.environ['HOME']+'/wt'; M=os.environ['HOME']+'/muts'; os.makedirs(M,exist_ok=True)
WF='wood_fuel.py'; IN='inputs.py'
L=[('null',WF,None,None,1),
('kw_half',WF,'if not math.isfinite(wood_sek) or not all(math.isfinite(v) for v in kw):','if not math.isfinite(wood_sek):',1),
('sek_half',WF,'if not math.isfinite(wood_sek) or not all(math.isfinite(v) for v in kw):','if not all(math.isfinite(v) for v in kw):',1),
('sim_guard_off',WF,'if not math.isfinite(wood_sek) or not all(math.isfinite(v) for v in kw):','if False:',1),
('hours_ge',WF,'if hours > 0.0 else None','if hours >= 0.0 else None',1),
('overflow_except',WF,'except OverflowError:\n        return None\n    return (liters','except KeyError:\n        return None\n    return (liters',1),
('parsed_guard',WF,'if parsed is None:','if False:',1),
('slots_error_off',WF,'if any(_slot_liters_and_hours(slot, stamps) is None for slot in slots):','if False:',1),
('price_isfinite',IN,'return converted if math.isfinite(converted) else None','return converted',1),
('units_isfinite',IN,'if not math.isfinite(converted):\n','if False:\n',1),
('power_isfinite',IN,'if converted is None or not math.isfinite(converted):','if converted is None:',1),
('flow_isfinite',IN,'if converted is None or not math.isfinite(converted) or converted < 0.0:','if converted is None or converted < 0.0:',1),
('no_record',IN,'        reader.health.record(reading)\n    return reading, state','        pass\n    return reading, state',1),
('step_ge',IN,'step > 0.0','step >= 0.0',1)]
def run(m):
    n,f,a,b,_=m; d=f'{M}/{n}'
    shutil.rmtree(d,ignore_errors=True)
    shutil.copytree(W,d,ignore=shutil.ignore_patterns('.git','node_modules','dev'),symlinks=True)
    p=f'{d}/custom_components/heatpump_optimizer/{f}'; s=open(p).read()
    if a is None: s+='\n# inert\n'
    else:
        c=s.count(a)
        if c!=1: return f'{n}: SETUP count={c}'
        s=s.replace(a,b)
    open(p,'w').write(s)
    try: r=subprocess.run([sys.executable,'tests/features_inputs.py'],cwd=d,env={**os.environ,'PYTHONPATH':'tests/hastub','PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True,timeout=200)
    except subprocess.TimeoutExpired: return f'{n}: TIMEOUT'
    o=r.stdout+r.stderr; fails=[l.strip()[:110] for l in o.splitlines() if l.strip().startswith('FAIL') or 'Traceback' in l]
    shutil.rmtree(d)
    return f"{n}: {'SURVIVED' if r.returncode==0 else 'KILLED'} rc={r.returncode} {fails[:2]}"
with cf.ThreadPoolExecutor(min(4,os.cpu_count())) as e:
    for r in e.map(run,L): print(r,flush=True)
