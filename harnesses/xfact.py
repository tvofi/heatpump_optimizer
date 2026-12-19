#!/usr/bin/env python3
"""D6-k3 cross-language fact harness. Run from a tree root: PYTHONPATH=.:tests/hastub python3 <this> <lang> [group,...|all] [--exclude group,...]
For every row of xfact_table.json in <lang> (a translation unit rowed false/stale because the code contradicts the
fact it states), counts the unit when BOTH hold in this tree: the unit's sentence is still present in the JSON leaf at
its key path, and the group's code-side sub-harness (a production seam driven, see GROUP_CMD) still reads > 0.
Count key: translation units still stating a fact the production seam contradicts. Prints RESULT false_rows=<n>.
Perturbation: remove/correct the sentence in translations/<lang>.json (text arm) or fix the code (code arm); both drop it."""
import json,os,re,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__))
GROUP_CMD={
 'two_tank_conditions':['tmp_c_en_00/h_twotank.py','.'],
 'wood_valve_gate':['tmp_c_en_00/h_woodvalve.py','.'],
 'max_temp_pricing':['tmp_c_de_00/harness_maxprice.py'],
 'comfort_weight_max':['tmp_c_en_01/h_bounds.py','.','--arm','comfort'],
 'tibber_hourly':['tmp_c_en_00/h_tibber.py','.'],
 'bad_format_goback':['tmp_c_py_a/h_474.py','.'],
 'comfort_band_base':['tmp_c_en_02/harness/h_comfort_base.py','.'],
 'GRIDFEE':['tmp_c_de_01/grid_fee_lines.py','--root','.'],
 'internal_gains':['tmp_c_en_02/harness/h_internal_gains.py','.'],
 'outage_first_kw':['tmp_c_en_02/harness/h_outage.py','.'],
 'aperture_bound_b':['tmp_c_de_01/learn_bounds.py','--root','.'],
 'lowlimit_only':['tmp_c_de_00/harness_lowlimit.py'],
 'wood_price_currency':['tmp_c_en_02/harness/h_wood_currency.py','.'],
}
# code-only readings: groups whose sub-harness also counts English/German text are read on the code value they print
CODE_KEY={'max_temp_pricing':r'max_ratio=([0-9.]+)','aperture_bound_b':r'aperture_min=([0-9.]+)','lowlimit_only':r'with_limit=([0-9.]+) without=([0-9.]+)'}
def code_contradicts(g):
  o=subprocess.run([sys.executable,os.path.join(H,GROUP_CMD[g][0])]+GROUP_CMD[g][1:],capture_output=True,text=True).stdout
  if g=='max_temp_pricing': return float(re.search(CODE_KEY[g],o).group(1))!=1.0
  if g=='aperture_bound_b': return abs(float(re.search(CODE_KEY[g],o).group(1))-1/3)>1e-3
  if g=='lowlimit_only': m=re.search(CODE_KEY[g],o); return m.group(1)!=m.group(2)
  m=re.search(r'RESULT (?:false_rows|refused)=(\d+)',o); return bool(m and int(m.group(1))>0)
lang=sys.argv[1]; sel=sys.argv[2] if len(sys.argv)>2 and not sys.argv[2].startswith('--') else 'all'
exc=sys.argv[sys.argv.index('--exclude')+1].split(',') if '--exclude' in sys.argv else []
T=[r for r in json.load(open(os.path.join(H,'xfact_table.json'))) if r['lang']==lang and (sel=='all' or r['group'] in sel.split(',')) and r['group'] not in exc]
d=json.load(open(f'custom_components/heatpump_optimizer/translations/{lang}.json'))
def leaf(kp):
  v=d
  for k in kp.split('/'): v=v.get(k,{}) if isinstance(v,dict) else {}
  return v if isinstance(v,str) else ''
cache={}; n=0
for r in T:
  if r['group'] not in cache: cache[r['group']]=code_contradicts(r['group'])
  present=' '.join(r['sentence'].split()) in ' '.join(leaf(r['kp']).split())
  hit=present and cache[r['group']]; n+=hit
  print(f"  {r['group']:22s} {r['kp']} present={present} code_contradicts={cache[r['group']]}")
print(f'RESULT false_rows={n}')
