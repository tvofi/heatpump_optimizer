"""lost_checks.py (no argument; cwd = tree). Evaluates the checks of BASE a5b4956115 lost at merge fe5bc6d3ee against the tree's production code.
Checks 1-4: the BASE statements, over the statements of the tree's tests/features_dhw.py they need. Check 5: rewritten on
simulate_trajectory_with_dhw(trail=). Check 6: BASE's _bp_hold less what the tree no longer has."""
import ast, sys, os, types, logging, subprocess, traceback
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; logging.disable(logging.CRITICAL)
BASE = 'a5b4956115'
def old(path): return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], text=True)
def names(node, ctx): return {x.id for x in ast.walk(node) if isinstance(x, ast.Name) and isinstance(x.ctx, ctx)}
def binds(n):
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): return {n.name}
    if isinstance(n, (ast.Import, ast.ImportFrom)): return {(a.asname or a.name).split('.')[0] for a in n.names}
    if isinstance(n, (ast.Assign, ast.AnnAssign)): return {x for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) for x in names(t, ast.Store)}
    return set()

class Rec:
    def __init__(self): self.rows = []
    def check(self, name, ok, detail=''):
        self.rows.append(bool(ok)); print('ok  ' if ok else 'FAIL', name, '|', str(detail)[:400], flush=True)
R = Rec()

def load(path):
    f = os.path.abspath(path); body = ast.parse(open(f).read(), f).body
    m = types.ModuleType('__main__'); m.__file__ = f; sys.modules['__main__'] = m; sys.argv = [f]
    return body, m.__dict__, f

def need_of(body, stmts):
    own = set().union(*(binds(s) for s in stmts)); need, todo = set(), [(len(body), set().union(*(names(s, ast.Load) for s in stmts)) - own)]
    while todo:
        at, ns = todo.pop()
        for nm in ns:
            for i in range(at - 1, -1, -1):
                if nm in binds(body[i]):
                    if i not in need: need.add(i); todo.append((i, names(body[i], ast.Load)))
                    break
    return sorted(need)

def run(stmt, g, f):
    try: exec(compile(ast.Module([stmt], []), f, 'exec'), g); return True
    except Exception as e:
        label = ast.unparse(stmt)[:160].replace('\n', ' ')
        print('ERR ', getattr(stmt, 'lineno', 0), type(e).__name__, str(e)[:200], '|', label)
        if label.startswith('R.check('): R.rows.append(False); print('FAIL', label)
        return False

def checks_1_to_4():
    body, g, f = load('tests/features_dhw.py')
    lost = [s for s in ast.parse(old('tests/features_dhw.py')).body if 1310 <= s.lineno <= 1376
            and not names(s, ast.Load) & {'_rdy_day'}]
    lost = [s for s in lost if not (isinstance(s, ast.FunctionDef) and s.name == '_rdy_day')]
    for i in need_of(body, lost): run(body[i], g, f)
    g['R'] = R
    for s in lost: run(s, g, f)

def check_5():
    import numpy as np
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
    from heatpump_optimizer.zone_physics import WalkTrail
    two = dict(two_zone_enabled=True)
    base = dict(dhw_enabled=True, max_electrical_power=6.0, mixing_valve_mode='manual', buffer_tank_volume=300.0, heat_loss_coefficient=0.15)
    layered = dict(one_store=True, combi_read_lower_probe=True, dhw_charge_below=0.0)
    wood = dict(wood_tank_configured=True, dhw_wood_coil_enabled=True, wood_tank_volume=500.0)
    kinds = {'separate': {}, 'layered': layered, 'uniform (charge_below 0.7)': dict(one_store=True, combi_read_lower_probe=False, dhw_charge_below=0.7),
             'wood coil': wood}
    out = {}
    for kind, extra in kinds.items():
        for zones, z in (('one zone', {}), ('two zones', two)):
            model = ThermalModel(ThermalParameters(**{**base, **extra, **z}))
            state = ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=40.0,
                                 buffer_tank_temperature=40.0, outdoor_temperature=5.0, wood_tank_temperature=60.0 if 'wood' in kind else None)
            rng, trail, off, walked = np.random.default_rng(1), WalkTrail(), {}, []
            plans, real = rng.uniform(0.0, 3.0, (2, 96)), trail.taken_up
            trail.taken_up = lambda *a: (lambda first: (walked.append(96 - first), first)[1])(real(*a))
            for k in range(30):
                weather = WeatherSeries(outdoor_temps=np.full(96, 5.0))
                got = model.simulate_trajectory_with_dhw(state, *plans, weather, trail=trail)
                whole = model.simulate_trajectory_with_dhw(state, *plans, weather)
                for name, a, b in zip(type(got)._fields, got, whole):
                    if a is None and b is None: continue
                    d = float(np.max(np.abs(np.asarray(a, dtype=float) - np.asarray(b, dtype=float))))
                    if d: off[name] = max(off.get(name, 0.0), d)
                plans = plans.copy(); plans[k % 2, rng.integers(96)] = rng.uniform(0.0, 3.0)
            out[f'{kind}, {zones}'] = (off, len(walked), round(sum(walked) / (30 * 96), 3))
    for group, pick in (('separate and layered', ('separate', 'layered')), ('uniform and wood coil', ('uniform', 'wood'))):
        sub = {k: v for k, v in out.items() if k.startswith(pick)}
        R.check(f'5 ({group}): resumed walk equals whole walk to the bit', all(not v[0] for v in sub.values()), {k: v[0] for k, v in sub.items()})
        R.check(f'5 ({group}): the walk is resumed, for under 0.8 of all steps', all(v[1] == 30 and v[2] < 0.8 for v in sub.values()),
                {k: ('taken_up calls', v[1], 'share', v[2]) for k, v in sub.items()})

def check_6():
    import inspect
    body, g, f = load('tests/features_plan.py')
    defs = [s for s in ast.parse(old('tests/features_plan.py')).body if isinstance(s, ast.FunctionDef) and s.name == '_bp_hold']
    fn = defs[0]; src = ast.unparse(fn)
    src = src.replace(', dhw_combi_tank_enabled=combi, combi_dhw_effectiveness=0.85', '')
    a = src.index('    with _sa_mk.patch'); b = src.index('        plan = opt.optimize', a)
    src = src[:a] + "    with _sa_mk.patch.object(_dsp_om, '_better_objective', ranked):\n" + src[b:]
    src = src.replace(', _dsp_om._at_exo', ', None').replace("(_dsp_om._better_objective, None)", "(_dsp_om._better_objective, None)")
    new = ast.parse(src).body
    for i in need_of(body, new): run(body[i], g, f)
    g['R'] = R
    for s in new: run(s, g, f)
    try:
        own = g['_bp_hold'](combi=False)
        R.check('6 and the buffer of a house with a hot-water tank of its own, for the same hot water',
                own[1] and len(own[0]) == 2 and own[0][1][0] < own[0][0][0] and abs(own[0][1][1] - own[0][0][1]) < 1e-6, repr(own))
    except Exception as e:
        traceback.print_exc(limit=4); R.check('6 two-tank house holds buffer', False, repr(e))

for fn in (checks_1_to_4, check_5, check_6):
    try: fn()
    except Exception as e:
        traceback.print_exc(limit=6); R.check(fn.__name__, False, repr(e))
print('TOTAL', len(R.rows), 'fail', R.rows.count(False))
