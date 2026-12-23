import sys,json,pathlib
sys.path[:0]=['tools/pr'];import ci_predict as c
r=pathlib.Path('.').resolve();cl=json.load(open(c.CLASS_RATCHET_CONFIG))['classes']
rm=c._load_ratchet_module(r)
print(sys.executable)
for k in('N-leaf-imports-solver','N-step-grid','N-staleness'):
    o,rc=c._run_enumerator(r,cl[k],150);print('##',k,'rc',rc,'got',rm.read_key(o,cl[k]['key']),'recorded',cl[k]['count'],'dep',c._missing_dep(o),'| ModuleNotFound lines',o.count('ModuleNotFoundError'));print('\n'.join(l for l in o.splitlines() if 'import_err' in l or 'RESULT' in l)[:700])
res=c.eval_class_ratchet(r,{'custom_components/heatpump_optimizer/services.yaml','custom_components/heatpump_optimizer/translations/en.json'})
print(res['summary'])
