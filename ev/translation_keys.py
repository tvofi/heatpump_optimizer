import json,string,sys
P='custom_components/heatpump_optimizer/'
files={'strings':P+'strings.json'}
for l in ('en','sv','de'): files[l]=P+f'translations/{l}.json'
def ph(s): return {f for _,f,_,_ in string.Formatter().parse(s) if f}
exp={}
for k,ps in [('no_token',set()),('http_status',{'status'}),('no_prices',set()),('no_homes',set()),('network',set()),('entity_empty',set()),('entity_no_series',set())]:
    exp[('exceptions','tibber_fetch_failed_'+k)]=ps; exp[('issues','price_feed_stale_'+k)]=ps
exp[('exceptions','tibber_fetch_failed')]={'error'}; exp[('issues','price_feed_stale')]={'error'}
exp[('exceptions','tibber_auth_failed')]={'status'}
band={'value','minimum','maximum'}
var={'min_above_target':{'minimum','target'},'max_below_target':{'maximum','target'},'night_above_day':{'night','day'},'day_window_empty':{'start','end'},'day_outside_band':band,'night_outside_band':band}
for v,ps in var.items():
    exp[('exceptions','comfort_band_'+v)]=ps|{'count'}; exp[('issues','comfort_band_contradiction_'+v)]=ps|{'count'}
exp[('issues','store_version')]={'store','stored','reads'}; exp[('issues','store_version_newer')]={'store'}
exp[('issues','pump_write_ignored')]={'entity','observed','value'}
exp[('exceptions','update_failed')]={'error'}; exp[('exceptions','solve_worker_fallback')]=None
bad=0
for name,f in files.items():
    d=json.load(open(f))
    for (sec,key),ps in exp.items():
        node=d.get(sec,{}).get(key)
        if node is None: print('MISSING',name,sec,key); bad+=1; continue
        texts=[node['message']] if sec=='exceptions' else [node.get('title',''),node.get('description','')]
        got=set().union(*map(ph,texts))
        if ps is not None and not got<=ps: print('EXTRA-PH',name,key,got-ps); bad+=1
        if ps is not None and got!=ps: print('note unused',name,key,ps-got)
    for sec in ('exceptions','issues'):
        for key in ('set_temperature_comfort_band_violation','apply_schedule_comfort_band_violation','comfort_band_contradiction'):
            if key in d.get(sec,{}): print('LEFTOVER',name,sec,key, ph(json.dumps(d[sec][key])))
print('bad',bad)
