#!/usr/bin/env python3
"""Independent recount of D5-s7-01 and D5-s7-02.
Metric: units of tests/features.py whose sentence, read in full with its context, has NO true reading, each shown by a
predicate written here (own route: tokenised production names, AST, runtime objects), one count per unit.
Run from the export root: PYTHONPATH=tests/hastub python3 $HOME/verify-D5-7/recount.py
Input: the finder's row list ($HOME/work/d5/truths.json from truths.py --out) supplies WHICH units; verdicts are mine.
Perturbation (code side, not comment side): --code-fixed gives production the dead names; the DEAD rows go to 0.
Null: eight sentences that are true must not be counted. ARGUABLE rows have a true reading, stated beside them.
"""
import ast, collections, importlib, inspect, io, json, os, re, sys, tokenize
from pathlib import Path
sys.path[:0] = ['tools/audit', 'tests']
import harness  # noqa: F401
PK = Path('custom_components/heatpump_optimizer')
M = lambda n: importlib.import_module('heatpump_optimizer.' + n)
P = lambda f: (PK / f).read_text()
S = Path('tests/features.py').read_text(); L = S.split('\n'); T = ast.parse(S)
names = set()
for p in PK.glob('[!.]*.py'):
    names |= {k.string for k in tokenize.generate_tokens(io.StringIO(p.read_text()).readline) if k.type == tokenize.NAME}
if '--code-fixed' in sys.argv:
    names |= {'_simulate_step_two_zone', 'single_valve_rates', '_substeps_and_loss', '_single_zone_rates', '_unflag_numbers', '_wind_speed_scale'}
fn = lambda n: next(x for x in ast.walk(T) if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name == n)
near = lambda line: min((x for x in ast.walk(T) if isinstance(x, ast.FunctionDef) and x.lineno <= line <= x.end_lineno), key=lambda x: x.end_lineno - x.lineno)
ret = lambda line: [x.value for x in near(line).body if isinstance(x, ast.Return)][-1]
val = lambda n: next(x.value for x in ast.walk(T) if isinstance(x, ast.Assign) and any(getattr(t, 'id', '') == n for t in x.targets))
block = lambda a, b: '\n'.join(L[a - 1:b])
def ec(line, name):  # is the cited early_cutoff.py line inside the function
    f = getattr(M('early_cutoff'), name, None) or next(getattr(c, name) for c in vars(M('early_cutoff')).values() if inspect.isclass(c) and hasattr(c, name))
    s, a = inspect.getsourcelines(f); return a <= line < a + len(s)
def calls_equal(a, b):  # the two _baseline_dhw_economics calls of lines a..b are one expression
    c = [ast.dump(x) for x in ast.walk(T) if isinstance(x, ast.Call) and getattr(x.func, 'attr', '') == '_baseline_dhw_economics' and a <= x.lineno <= b]
    return len(c) == 2 and c[0] == c[1]
def arms(a, b):
    return sum(any(isinstance(y, ast.Compare) and 'house_heat_loss_samples' in ast.unparse(y.left) and ast.unparse(y.comparators[0]) == '0' for y in ast.walk(x.args[1]))
               for x in ast.walk(T) if isinstance(x, ast.Call) and getattr(x.func, 'attr', '') == 'check' and a < x.lineno < b and len(x.args) > 1)
cl = M('curve_learning'); ktree = lambda: next(ast.literal_eval(x) for x in [val('_LF_SHARED')] ) if False else None
# index -> predicate that is True when the sentence HOLDS
H = {
 0: lambda: next(len(n.elts) for n in ast.walk(val('_ho_saved')) if isinstance(n, ast.Tuple)) == 5,
 1: lambda: sum(isinstance(n, ast.Raise) and 'ServiceValidationError' in ast.unparse(n) for n in ast.walk(ast.parse(P('services.py')))) == 13,
 2: lambda: __import__('plants')._cp_coord(samples=150)._sysid.kind == 'ceiling_probe',
 3: lambda: 1e20 < M('store').ABSURD,
 4: lambda: M('mixing_valve').buffer_modelled(True, 'none') is False,
 5: lambda: len(ret(14925).elts) == 5,
 6: lambda: re.search(r'wider temperature swings', P('services.yaml') + P('strings.json')) is not None,
 7: lambda: 'wood' not in ast.unparse(fn('_sv_published_pct')),
 8: lambda: '_wind_speed_scale' in names,
 **{i: (lambda n: lambda: n in names)(n) for i, n in {9: '_simulate_step_two_zone', 10: '_simulate_step_two_zone', 11: 'single_valve_rates', 12: '_substeps_and_loss', 13: '_substeps_and_loss', 14: '_substeps_and_loss', 15: '_substeps_and_loss', 16: '_single_zone_rates', 17: '_unflag_numbers'}.items()},
 18: lambda: M('thermal_model').ThermalParameters().max_electrical_power == 6.0,
 19: lambda: 'fromisoformat' in inspect.getsource(M('coordinator').HeatPumpOptimizerCoordinator._async_learn_price_shape),
 20: lambda: callable(getattr(M('thermal_learning'), '_replay_interval', None)),
 21: lambda: abs(30 * cl.MAX_DOWN_PER_WEEK - 6.0) < 1e-9,
 22: lambda: ec(201, 'release'), 23: lambda: ec(215, '_exempt'), 24: lambda: ec(266, '_cycle_guard'), 25: lambda: ec(275, '_other_zone_cold'),
 26: lambda: ec(275, '_other_zone_cold'), 27: lambda: ec(284, '_reading'), 28: lambda: 'released' in P('early_cutoff.py').split('\n')[163], 29: lambda: ec(264, '_cycle_guard'),
 30: lambda: 'peak_cost' in {getattr(n.func, 'id', getattr(n.func, 'attr', '')) for n in ast.walk(next(x for x in ast.walk(ast.parse(P('optimizer.py'))) if isinstance(x, ast.FunctionDef) and x.name == '_grid_terms')) if isinstance(n, ast.Call)},
 31: lambda: 'None' not in inspect.getsource(M('coordinator').HeatPumpOptimizerCoordinator._current_spot_price).split('return')[-1],
 32: lambda: 'heating then hot-water' in ast.get_docstring(fn('_fz_boundary')).lower(),
 33: lambda: M('thermal_model').ThermalParameters().dhw_tank_volume == 300.0,
 34: lambda: sum(float(x) for x in re.findall(r'"(?:space|dhw)".*?kwh=([\d.]+)', ast.get_source_segment(S, fn('_ux6_book')))) == 100.0,
 35: lambda: 'ratio_ewma' not in block(78300, 78643),
 36: lambda: 'not any(np.array_equal(s, _sv_dhw[0][1])' not in S,
 37: lambda: '"max": 70' in ast.get_source_segment(S, fn('_sk_inp')),
 38: lambda: len(val('_LF_SHARED').elts) == 9,
 39: lambda: ast.unparse(ret(16850)).startswith('injected'),
 40: lambda: 33 < 20.0 / ((3 * 0.2 + 20.0) / 4) < 35,
 41: lambda: (72 - 24) * 0.25 == 24,
 42: lambda: any(getattr(n, 'id', '') == 'samples' for b in fn('_fb_running').body for n in ast.walk(b)),
 43: lambda: 'Applies to layered combi stores too' not in ' '.join(P('optimizer.py').split()),
 44: lambda: sum(str(e.value).startswith('handle_') for e in ast.walk(val('_HPO_MOVED')) if isinstance(e, ast.Constant) and isinstance(e.value, str)) == 11,
 45: lambda: len(M('narrative').TEMPLATES) == 2,
 46: lambda: '_tiny.buffer_max_temp' not in block(33985, 34010),
 47: lambda: M('config_flow').RANGE_SLAB_HEAT_TRANSFER[0] == 0.01,
 48: lambda: '0.0 < (_fm_2z_seen' not in S,
 49: lambda: 'self._dhw_temperature or' in P('coordinator.py'),
 50: lambda: '_as_float' in P('coordinator.py'),
 51: lambda: len(M('dhw_planner').DhwPlan.__dataclass_fields__) == 14,
 52: lambda: len(P('dhw_planner.py').split('\n')) >= 3920,
 53: lambda: 300 <= 130 < 450,
 54: lambda: 'room_temp' in ast.unparse(val('_R9P5_MEASURED')),
 55: lambda: M('name_match').family('W') != 'power',
 56: lambda: 'SAME config entry' not in P('coordinator.py'),
 57: lambda: len(ret(2150).elts) == 3, 58: lambda: 'plan' not in ast.unparse(ret(87610)), 59: lambda: 'plan' not in ast.unparse(ret(87635)),
 60: lambda: 'for x in plan' not in ast.unparse(ret(87770)), 61: lambda: isinstance(ret(67670), ast.Tuple),
 62: lambda: '("JSON-string finite n", _fin773, 0.0)' in S,
 63: lambda: 'raised' not in M('tariff').PeakTracker.threshold_kw.__doc__,
 64: lambda: __import__('numpy').isclose(M('tariff').realised_peak(__import__('numpy').array([0., 0, 8, 8, 8, 8, 0, 0]), __import__('numpy').zeros(8), 60, 0.25), 4.0),
 65: lambda: 'last_reset' in names or any('last_reset' in p.read_text() for p in PK.glob('[!.]*.py')),
 66: lambda: '"tripped": True' not in block(81200, 81216),
 67: lambda: 'floor_c == 54.0' in block(104002, 104015),
 68: lambda: re.search(r'dhw|tank', P('thermal_model.py').split('\n')[1547].split('=')[0].replace('cop_sees_dhw', '')) is not None,
 69: lambda: arms(53463, 53745) == 7,
 70: lambda: any(Path(r).rglob('learner_gates.py').__next__() for r in ('tests', 'tools', str(PK)) if list(Path(r).rglob('learner_gates.py'))),
 71: lambda: inspect.getsource(M('thermal_learning').ThermalLearning._close_interval).count('HOUSE_LOSS_MIN_SAMPLE_HOURS or dt_h') == 0,
 72: lambda: len(re.findall(r'_score_day == \{\}', block(54684, 54742))) == 4,
 73: lambda: M('config_flow').RANGE_SLAB_HEAT_TRANSFER[0] == 0.01 or 'slab_heat_transfer=0.01' not in block(33985, 34010).replace(' ', ''),
 74: lambda: len(list((PK / 'translations').glob('[!.]*.json'))) == 3,
 75: lambda: not calls_equal(38296, 38310), 76: lambda: not calls_equal(38364, 38374),
 77: lambda: len(M('dhw_planner').DhwPlan.__dataclass_fields__) == 14, 78: lambda: len(M('dhw_planner').DhwPlan.__dataclass_fields__) == 14,
 79: lambda: 'utc_instant(now)' not in P('wood_fuel.py'),
}
ARGUABLE = {
 48: 'the lower floor moves by under a tenth of the upper: "moves" read as materially',
 56: 'the same comment goes on to say the streak is kept per solve gate and per (hass, entry)',
 58: 'describes the two temperatures, omits the first returned value', 59: 'describes the temperature, omits the draw returned with it',
 63: 'true of threshold_kw called without `when`, as the oracle calls it',
 75: 'the sentence is true (no wood input exists); the check is vacuous, two identical calls',
 76: 'the sentence is true (no wood input exists); the check is vacuous, two identical calls',
}
rows = json.load(open(os.path.expanduser('~/work/d5/truths.json')))
strict, arg, true_, err = (collections.defaultdict(set) for _ in range(4))
for i, r in enumerate(rows):
    u = r['units'][0]
    try: holds = bool(H[i]())
    except Exception as e: err[r['dim']].add(u); print('ERR', i, type(e).__name__, e); continue
    t = 'TRUE' if holds else 'ARGUABLE' if i in ARGUABLE else 'FALSE'
    {'TRUE': true_, 'ARGUABLE': arg, 'FALSE': strict}[t][r['dim']].add(u)
    if t != 'FALSE': print(t, i, r['dim'], r['line'], repr(r['phrase'][:60]), ARGUABLE.get(i, ''))
for d, f in (('D5', 'D5-s7-01'), ('D6', 'D5-s7-02')):
    print(f"RESULT {f}_strict_false={len(strict[d])} units; arguable={len(arg[d] - strict[d])}; true={len(true_[d] - strict[d] - arg[d])}; errors={len(err[d])}")
dead = sum(not H[i]() for i in range(8, 18)); print(f"RESULT dead_name_rows={dead}")
nulls = [M('thermal_model').ThermalParameters().dhw_tank_volume == 200.0, 'finite_float' in names, '_comparable_ts' in names, 'plain_types' in names,
         abs(30 * cl.STEP_K - 6.0) < 1e-9, M('fabric_learning').HOUSE_LOSS_ALPHA == 0.02, 'threshold_kw' in names, ec(240, 'release')]
print(f"RESULT null_contradicted={nulls.count(False)} of {len(nulls)}")
print(f"RESULT vacuous_self_comparisons={calls_equal(38296, 38310) + calls_equal(38364, 38374)}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
