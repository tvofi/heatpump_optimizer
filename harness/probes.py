"""cwd = head. The levels a combi store takes from its probes, all answers and probe shapes (values only, the tree's own check compares four fields with two)."""
import sys
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
from types import SimpleNamespace as N
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import thermal_model as tm, tank_memory as mem
from heatpump_optimizer.inputs import InputReading as IR
T = datetime(2026, 1, 5, tzinfo=timezone.utc)
plan = N(dhw_temp_trajectory=[51., 52.], buffer_temp_trajectory=[31., 32.], timestamps=[T, T + timedelta(minutes=15)])
P = {'two': (('top', 48.), ('low', 33.)), 'top_only': (('top', 48.), (None, None)), 'buffer_only': ((None, None), ('low', 33.)), 'same': (('mid', 44.), ('mid', 44.)), 'none': ((None, None), (None, None))}
WANT = {'two': None, 'top_only': (48., 31.), 'buffer_only': (33., 31.), 'same': (44., 31.), 'none': (51., 31.)}
base = tm.store_as_two_tanks({'dhw_enabled': True, 'mixing_valve_mode': 'smart_write', 'dhw_combi_tank_enabled': True, 'buffer_tank_volume': 500.})
bad = 0
for a in ('layered', 'unasked', 'uniform', 'tank_in_tank'):
    p = tm.ThermalParameters.from_config({**base, 'combi_store': a, 'combi_charge_below': .7 if a == 'uniform' else 0.})
    for k, (d, b) in P.items():
        got = tuple(mem.tank_levels(p.one_store, IR('dhw', *d), IR('buf', *b), plan, T, read_lower=p.combi_read_lower_probe))
        want = WANT[k] or (48., 33. if a in ('layered', 'unasked') else 31.)
        ok = got[:2] == want; bad += not ok; print('ok ' if ok else 'BAD', a, k, got, 'learns', tm.dhw_probe_isolated(p))
print('bad', bad)
