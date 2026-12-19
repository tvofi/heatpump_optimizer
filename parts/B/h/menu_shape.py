"""D6-s1 partB: the options-menu shape stated in docs/configuration.md 'Changing settings later'
against config_flow._MENU_NODES (the production node registry the options flow walks).
Run from worktree root: PYTHONPATH=tests/hastub python3 <this>
Key: counts derived from _MENU_NODES; doc numbers parsed from the paragraph's words.
RESULT mismatches=N"""
import re,sys
sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import config_flow as cf, settings_index as si
W={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9}
doc=open('docs/configuration.md',encoding='utf-8').read()
para=doc[doc.index('There are **'):doc.index('| Setting | Default | Choices |')]
para=re.sub(r'\s+',' ',para)
nodes=cf._MENU_NODES; menus=[n for n in nodes if isinstance(n,si.Menu)]
pages=si.pages_of(nodes)
code={'pages':len(pages),
      'first_level':sum(1 for n in nodes if n.menu==si.INIT_STEP),
      'groups':sum(1 for n in menus if n.menu==si.INIT_STEP),
      'groups_holding_a_group':len({n.menu for n in menus if n.menu!=si.INIT_STEP})}
d={'pages':int(re.search(r'There are \*\*(\d+) pages',para).group(1)),
   'first_level':W[re.search(r'first level has (\w+) entries',para).group(1)],
   'groups':W[re.search(r'entries: (\w+) groups',para).group(1)],
   'groups_holding_a_group':W[re.search(r'and (\w+) groups hold a further group',para).group(1)]}
row=re.search(r'\| Power and solar sensors \| [^|]*?the (\w+) power/energy meters',doc)
d['metering_power_energy_meters']=W[row.group(1)]
code['metering_power_energy_meters']=sum(1 for r in cf._OPTION_FIELDS if r.step=='entities_metering' and r.group=='meters'
    and type(r.widget).__name__=='EntitySelector'
    and any(dc in ('power','energy') for f in r.widget.config.get('filter',[]) for dc in f.get('device_class',[])))
mm=0
for k in code:
    ok=code[k]==d[k]; mm+=not ok
    print(('ok ' if ok else 'MISMATCH ')+f'{k}: doc={d[k]} code={code[k]}')
print(f'RESULT mismatches={mm}')
