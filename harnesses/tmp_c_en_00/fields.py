import sys
sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import config_flow as cf
from homeassistant.helpers import selector
for r in cf._OPTION_FIELDS:
    w=r.widget; extra=''
    if isinstance(w,selector.NumberSelector):
        c=w.config; extra='min=%s max=%s unit=%s'%(c.get('min'),c.get('max'),c.get('unit_of_measurement'))
    elif hasattr(w,'config'):
        c=w.config; extra=str({k:c[k] for k in c if k in('options','domain','device_class','multiple')})[:200]
    d=r.default
    print(r.step, r.group, r.key, repr(d)[:60], type(w).__name__, extra, sep='\t')
