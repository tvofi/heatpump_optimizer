"""D6-s1 partB: docs/configuration.md says the Temperature settings form refuses N
combinations (spelled in the sentence 'The form refuses <N> combinations'). Drive the
production validator comfort_band.errors -- what async_step_temperature calls -- over every
one- and two-field change of the shipped defaults on the step's own slider grids and count
the distinct refusal kinds (field, error code) it returns.
Run from worktree root: PYTHONPATH=tests/hastub python3 <this>
RESULT doc_count=N refusal_kinds=M mismatch=|M-N|"""
import itertools,re,sys
sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import config_flow as cf, comfort_band as cb, const as C
W={'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8}
doc=re.sub(r'\s+',' ',open('docs/configuration.md',encoding='utf-8').read())
n=W[re.search(r'The form refuses (\w+) combinations',doc).group(1)]
keys=['target_temperature','min_temperature','max_temperature','comfort_temp_day','comfort_temp_night','day_start_hour','day_end_hour']
base={k:float(getattr(C,'DEFAULT_'+[c for c in dir(C) if c.startswith('CONF_') and getattr(C,c)==k][0][5:])) for k in keys}
def grid(k):
    c=cf._prefill_row(k).widget.config; s=float(c['step']); v=float(c['min']); out=[]
    while v<=float(c['max'])+1e-9: out.append(round(v,2)); v+=s
    return out
G={k:grid(k) for k in keys}
kinds=set()
for k in keys:
    for v in G[k]: kinds|=set(cb.errors({**base,k:v},{}).items())
for a,b in itertools.combinations(keys,2):
    for va in G[a][::2]:
        for vb in G[b][::2]: kinds|=set(cb.errors({**base,a:va,b:vb},{}).items())
for x in sorted(kinds): print(*x)
print(f'RESULT doc_count={n} refusal_kinds={len(kinds)} mismatch={abs(len(kinds)-n)}')
