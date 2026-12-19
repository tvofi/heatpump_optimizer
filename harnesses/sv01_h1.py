import json,re,sys
sys.path.insert(0,'custom_components/heatpump_optimizer')
src=open('custom_components/heatpump_optimizer/const.py').read()
mn=float(re.search(r'^SOLAR_APERTURE_MIN: Final = ([0-9.]+)',src,re.M).group(1))
mx=float(re.search(r'^SOLAR_APERTURE_MAX: Final = ([0-9.]+)',src,re.M).group(1))
sv=json.load(open('custom_components/heatpump_optimizer/translations/sv.json'))
o=sv['options']['step']
texts=[o['learning_features']['sections']['model']['data_description']['solar_aperture_learning_enabled'],o['assistant']['data_description']['solar_aperture_learning_enabled']]
WORDS={'en tredjedel':1/3,'hälften':0.5,'det dubbla':2.0,'det tredubbla':3.0}
lo=hi=0
for t in texts:
    m=re.search(r'mellan (.+?) och (.+?) av det konfigurerade',t)
    a,b=m.group(1),m.group(2)
    va=WORDS.get(a,None) if a in WORDS else float(a.replace(',','.'))
    vb=WORDS.get(b,None) if b in WORDS else float(b.replace(',','.'))
    lo+=abs(va-mn)>1e-9; hi+=abs(vb-mx)>1e-9
print(f'MISMATCH={lo} (lower bound text vs SOLAR_APERTURE_MIN={mn}); NULL_CONTROL_UPPER_MISMATCH={hi} (SOLAR_APERTURE_MAX={mx})')
