import json,sys
sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import config_flow as cf
S=json.load(open('custom_components/heatpump_optimizer/strings.json'))
def label(step,key,group):
    st=S.get('options',{}).get('step',{}).get(step,{})
    if group:
        sec=st.get('sections',{}).get(group,{})
        l=sec.get('data',{}).get(key)
        if l: return l
    return st.get('data',{}).get(key)
def w(widget):
    c=getattr(widget,'config',None)
    if isinstance(c,dict):
        d={k:c[k] for k in ('min','max','step','unit_of_measurement','options','domain','mode') if k in c}
        if 'options' in d: d['options']=[o if isinstance(o,str) else o.get('value') for o in d['options']]
        return type(widget).__name__+json.dumps(d,default=str,ensure_ascii=False)
    return repr(widget)[:80]
for r in cf._OPTION_FIELDS:
    if r.default is cf._DYNAMIC: print(r.step,r.key,'DYNAMIC',sep='\t'); continue
    print(r.step,r.key,repr(r.default)[:60],w(r.widget),r.group,label(r.step,r.key,r.group),sep='\t')
