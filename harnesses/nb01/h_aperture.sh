python3 -c "
import json,re
nb=json.load(open('custom_components/heatpump_optimizer/translations/nb.json'))
c=open('custom_components/heatpump_optimizer/const.py').read()
lo=float(re.search(r'^SOLAR_APERTURE_MIN: Final = ([0-9.]+)',c,re.M).group(1))
mm=0
for k in ('learning_features','assistant'):
    s=nb['options']['step'][k]
    d=(s['sections']['model']['data_description'] if k=='learning_features' else s['data_description'])['solar_aperture_learning_enabled']
    if 'en tredjedel' in d and abs(lo-1/3)>1e-3: mm+=1
print('MISMATCH=%d'%mm)"
