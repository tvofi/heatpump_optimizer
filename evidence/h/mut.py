import subprocess,sys,os,shutil,threading,queue,time
H=os.path.expanduser('~'); W=H+'/wt'; P='custom_components/heatpump_optimizer/'
S=['tests/features_surface.py']; D=['tests/debug_collect.py']
M=[
('doc_any',P+'debugger.py','async_setup_debugger(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry','async_setup_debugger(hass: HomeAssistant, entry: Any',['tests/doc_claims.py']),
('card_layout',P+'www/heatpump-optimizer-card.js','this.applyTopology({ [tank]: on }','this.applyTopology({ layout: this.storedLayout() || "single_tank_valve", [tank]: on }',['tests/plan_view.py','tests/card.mjs']),
('button_warn',P+'button.py','_LOGGER.debug(\n                "The interval diagnosis','_LOGGER.warning(\n                "The interval diagnosis',['tests/features_actuation.py']),
('svc_warn',P+'services.py','_LOGGER.debug("The interval diagnosis','_LOGGER.warning("The interval diagnosis',S),
('svc_nocause',P+'services.py','        ) from error\n    return {"diagnosis"','        )\n    return {"diagnosis"',S),
('toggles_dropped',P+'services.py','{**entry.data, **entry.options, **toggles}','{**entry.data, **entry.options}',S),
('nothing_guard',P+'services.py','if not written and positions is None:','if False:',S),
('layout_written_always',P+'services.py','if layout else {}), **plumbing','if True else {}), **plumbing',S),
('toggles_not_stored',P+'services.py','**plumbing, **toggles}\n    if not','**plumbing}\n    if not',S),
('price_error',P+'issues.py','_LOGGER.debug("%s", reason, exc_info=exc_info)','_LOGGER.error("%s", reason, exc_info=exc_info)',S),
('recover_always_info',P+'coordinator.py','issues.log_price_recovered(recovered, self.last_update_success)','issues.log_price_recovered(recovered, True)',S),
('recover_never_info',P+'coordinator.py','issues.log_price_recovered(recovered, self.last_update_success)','issues.log_price_recovered(recovered, False)',S),
('unexpected_error',P+'coordinator.py','_LOGGER.debug("Error updating Heat Pump Optimizer','_LOGGER.error("Error updating Heat Pump Optimizer',S),
('repair_text',P+'strings.json','Check that sensors read sensibly and confirm nothing about the house or heating system changed.','Nothing is required from you.',S),
('unit_fraction',P+'services.py','_UNIT_FRACTION = _float_range(0.0, 1.0)','_UNIT_FRACTION = _float_range(1.0, 1.0)',S),
('dumps_nofinite',P+'debugger.py','json.dumps(_finite(value)','json.dumps((value)',D),
('parsed_nofinite',P+'debugger.py','return _finite(json.loads(text))','return json.loads(text)',D),
]
q=queue.Queue(); [q.put(m) for m in M]
def work(i):
    T=f'{H}/slot{i}'; shutil.copytree(W,T,symlinks=True,dirs_exist_ok=True)
    env={**os.environ,'PYTHONPATH':'tests/hastub','HPO_PLANDATA':f'{T}/plandata-tmp'}
    while True:
        try: n,f,a,b,cs=q.get_nowait()
        except queue.Empty: return
        src=open(f'{W}/{f}').read(); c=src.count(a)
        if c!=1: print(f'BADSPEC {n} occurrences={c}',flush=True); continue
        open(f'{T}/{f}','w').write(src.replace(a,b)); t=time.time(); out='';rc=0
        for s in cs:
            r=subprocess.run(['node' if s.endswith('mjs') else sys.executable,s],cwd=T,env=env,capture_output=True,text=True); out+=r.stdout+r.stderr; rc=r.returncode
        open(f'{T}/{f}','w').write(src); open(f'{H}/ev/h/mut_{n}.log','w').write(out)
        fl=[l.strip()[:200] for l in out.splitlines() if l.strip().startswith(('FAIL ','Traceback','FAIL:')) and 'a16:' not in l]
        print(('KILLED' if rc else 'SURVIVED'),n,f'rc={rc} {time.time()-t:.0f}s',cs[-1],'|',' || '.join(fl[:3]),flush=True)
ts=[threading.Thread(target=work,args=(i,)) for i in range(4)]
[t.start() for t in ts];[t.join() for t in ts]; print('MUT-DONE')
