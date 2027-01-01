"""V2 for D5-s3-01, -69, -70, by the verifier's own metrics (none of the finder's code is imported).
Run from the tree's root: PYTHONPATH=tests/hastub python3 ~/verify-D5-3/v2_small.py
tap_over_tank = languages whose rendered note, for one real store, states a tap figure above the tank figure that feeds it,
  reading each figure by the clause that holds it (the clause naming the tap / the tank), numbers from combi_store_text's own values.
absent_md     = .md names in `#` comments and docstrings (tokenize/ast, whole package) that no file of the tree bears.
history_only  = `#` comment blocks that match only 'Added|Introduced|Moved|Removed|New|Since in/by vX.Y', whole package."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k,"1")
import sys,re,io,ast,tokenize,pathlib,inspect
sys.path[:0]=['.','tests/hastub']
import custom_components.heatpump_optimizer.comfort_band as cb

import unittest.mock as mock
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
# the warmest store setpoint of the grid that real parameters judge too cool for the tap
def store():
    import dataclasses
    for held in (50.,45.,40.,35.):
        p=dataclasses.replace(ThermalParameters(),one_store=True,dhw_enabled=True,dhw_setpoint=held,buffer_max_temp=held)
        if cb.store_short_of_tap(p,p.dhw_tank_setpoint): return p,held
    return None,'none'
p,why=store(); print('store',why)
TAP={'en':r'about (\d+) °C at the tap','sv':r'(\d+) °C i kranen','nb':r'(\d+) °C i kranen','da':r'(\d+) °C i hanen','de':r'(\d+) °C am Hahn','fi':r'hanaan noin (\d+) °C'}
TANK={'en':r'takes (\d+) °C in the tank','sv':r'kräver (\d+) °C i tanken','nb':r'krever (\d+) °C i tanken','da':r'kræver (\d+) °C i tanken','de':r'erfordert (\d+) °C im Speicher','fi':r'vaatii varaajaan (\d+) °C'}
bad=[]
if p:
    with mock.patch.object(cb.ThermalParameters,'from_config',staticmethod(lambda c:p)):
        for l in TAP:
            t=cb.combi_store_text(l,{})['combi_note']; a,b=int(re.search(TAP[l],t)[1]),int(re.search(TANK[l],t)[1])
            print(l,'held',p.dhw_tank_setpoint,'tap',a,'tank',b); bad+= [l] if a>b else []
    print('RESULT tap_over_tank=%d of %d'%(len(bad),len(TAP)),bad)
P=pathlib.Path('custom_components/heatpump_optimizer'); names={p.name for p in pathlib.Path('.').rglob('*.md') if 'round13' not in str(p)}
md=[];hist=[]
for p in sorted(P.glob('[!.]*.py')):
    s=p.read_text(); items=[(t.start[0],t.string) for t in tokenize.generate_tokens(io.StringIO(s).readline) if t.type==tokenize.COMMENT]
    block=[]
    for ln,c in items+[(10**9,'')]:
        if block and ln!=block[-1][0]+1:
            txt=' '.join(b[1].lstrip('# ') for b in block)
            if re.fullmatch(r'\W*(Added|Introduced|Moved|Removed|New|Since)\b.{0,12}\bv?\d+\.\d[\d.]*\W*',txt,re.I): hist.append((p.name,block[0][0],txt))
            block=[]
        block.append((ln,c))
    for n in ast.walk(ast.parse(s)):
        if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and ast.get_docstring(n): items.append((n.body[0].lineno,ast.get_docstring(n)))
    for ln,c in items:
        for m in re.findall(r'[\w-]+\.md\b',c):
            if m not in names: md.append((p.name,ln,m))
print('RESULT absent_md=%d'%len(md),md); print('RESULT history_only=%d'%len(hist),hist)
