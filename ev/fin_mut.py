# runs only finite_boundary's new check, unmutated and with _known_prices_for keeping non-finite rows / with the fee read raw
import sys,os; sys.path[:0]=["custom_components","tests/hastub","tests"]
import finite_boundary as fb
from heatpump_optimizer import coordinator as c
def go(tag):
    b=len(getattr(fb.R,"failures",[]) or []); print("==",tag,flush=True); fb._solve_prices_are_finite()
go("head")
def raw(i):
    v=i.get("total")
    try: return float(v)
    except (TypeError,ValueError): return None
o=c._raw_value; c._raw_value=raw; go("mutant: _raw_value keeps non-finite"); c._raw_value=o
