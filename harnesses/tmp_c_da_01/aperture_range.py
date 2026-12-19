#!/usr/bin/env python3
"""D6 c_da_01 harness: da.json solar_aperture_learning_enabled states the learned solar-gain scale range;
compare it with the clamp the learner applies (coordinator np.clip(..., SOLAR_APERTURE_MIN, SOLAR_APERTURE_MAX)).
Usage (from tree root): python3 aperture_range.py [ROOT]
Key: each da.json leaf under .../data_description/solar_aperture_learning_enabled; the stated (low, high)
parsed from "mellem <low> og <high> af den konfigurerede værdi" (words: en tredjedel=1/3, en fjerdedel=0.25,
halvdelen=0.5, det dobbelte=2, det tredobbelte=3, or a decimal); false when it differs from the constants.
Prints RESULT checked=<n> and RESULT false_rows=<n>."""
import sys,os,json,re
root=sys.argv[1] if len(sys.argv)>1 else '.'
P=os.path.join(root,'custom_components/heatpump_optimizer/')
src=open(P+'const.py').read()
lo=float(re.search(r'^SOLAR_APERTURE_MIN: Final = ([0-9./ ]+)$',src,re.M).group(1).strip().replace(' ','') if '/' not in re.search(r'^SOLAR_APERTURE_MIN: Final = (.+)$',src,re.M).group(1) else eval(re.search(r'^SOLAR_APERTURE_MIN: Final = (.+)$',src,re.M).group(1)))
hi=float(eval(re.search(r'^SOLAR_APERTURE_MAX: Final = (.+)$',src,re.M).group(1)))
assert re.search(r'np.clip\(\s*m\["scale"\] \+ m\["cov"\] / m\["var"\],\s*SOLAR_APERTURE_MIN,\s*SOLAR_APERTURE_MAX',open(P+'coordinator.py').read()), 'clamp seam moved'
W={'en tredjedel':1/3,'en fjerdedel':0.25,'halvdelen':0.5,'det dobbelte':2.0,'det tredobbelte':3.0}
def val(t):
    t=t.strip(); return W.get(t, float(t.replace(',','.')) if re.fullmatch(r'\d+(?:[.,]\d+)?',t) else None)
bad=n=0
def walk(v,path=''):
    global bad,n
    if isinstance(v,dict):
        for k,x in v.items(): walk(x,path+'/'+k)
    elif path.endswith('data_description/solar_aperture_learning_enabled'):
        m=re.search(r'mellem (.+?) og (.+?) af den konfigurerede værdi',v); n+=1
        st=(val(m.group(1)),val(m.group(2))) if m else (None,None)
        ok=st[0] is not None and abs(st[0]-lo)<1e-9 and abs(st[1]-hi)<1e-9
        print(f'{path}: stated={st} code=({lo},{hi}) -> {"true" if ok else "false"}'); bad+=not ok
walk(json.load(open(P+'translations/da.json')))
print(f'RESULT checked={n}'); print(f'RESULT false_rows={bad}')
