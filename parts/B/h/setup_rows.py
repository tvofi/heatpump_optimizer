"""D6-s1 partB: every settings-table row under a setup-wizard heading of
docs/configuration.md must be a field the production step renders.
Instrumented: config_flow.HeatPumpOptimizerConfigFlow.async_step_<step>(None) -> data_schema.
Key: a row counts as on-screen when its Setting text equals the config-strings label of a
key the rendered schema holds. Run from worktree root: PYTHONPATH=tests/hastub python3 <this>
RESULT rows_not_on_screen=N"""
import asyncio,json,re,sys
sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import config_flow as cf
S=json.load(open('custom_components/heatpump_optimizer/strings.json'))
STEPS={'4 · Temperature settings':'temperature','Describe your building':'building_describe','Your heat pump':'building_extras',
 'Thermal model & optimization':'thermal','Two-zone & solar configuration':'zones','6 · Hot water':'dhw','7 · Weather sensitivity':'weather_sensitivity'}
def norm(s): return re.sub(r'\s*\([^)]*\)\s*$','',re.sub(r'[*`]','',s).strip().lower())
rendered={}
for st in set(STEPS.values()):
    f=cf.HeatPumpOptimizerConfigFlow(); f._data={}
    keys=[str(k) for k in asyncio.run(getattr(f,'async_step_'+st)(None))['data_schema'].schema]
    lab=S['config']['step'][st].get('data',{})
    rendered[st]={norm(lab.get(k,k)) for k in keys}
step=None;hdr=False;bad=0;n=0
for i,l in enumerate(open('docs/configuration.md',encoding='utf-8'),1):
    if l.startswith('## Changing settings later'): break
    m=re.match(r'#{3,4} (.*)',l)
    if m:
        step=next((v for k,v in STEPS.items() if m.group(1).startswith(k)),None); hdr=False; continue
    if not step or not l.startswith('|'): continue
    c=[x.strip() for x in l.strip().strip('|').split('|')]
    if c[0]=='Setting': hdr=True; continue
    if set(c[0])<=set('-:') or not hdr: continue
    n+=1
    if norm(c[0]) not in rendered[step]:
        bad+=1; print(f'L{i}\t{step}\t{c[0]!r} is not a field of the rendered step')
print(f'RESULT rows={n} rows_not_on_screen={bad}')
