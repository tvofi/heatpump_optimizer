python3 -c "
import json
nb=json.load(open('custom_components/heatpump_optimizer/translations/nb.json'));en=json.load(open('custom_components/heatpump_optimizer/translations/en.json'))
f=nb['services']['apply_schedule']['fields']
mm=0
for k in ('comfort_temp_day',):
    if 'heating day' in en['services']['apply_schedule']['fields'][k]['description'] and 'døgn' in f[k]['description']: mm+=1
print('MISMATCH=%d'%mm)
# null control: the day_start_hour name uses dagen
print('NULL=%d'%int('døgn' in f['day_start_hour']['name']))"
