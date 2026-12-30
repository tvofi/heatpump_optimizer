"""loosened_d.py [fault]; cwd = tree. Finding D: the rows the check on missed hot water reads, and whether it fails with the fault it was written for.
fault: ship_charges as at d3371c25c8 (a full solve and a combi store ship the plan unheld). Runs the statements of tests/features_plan.py the check needs."""
import ast, sys, os, types, logging
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; logging.disable(logging.CRITICAL)
fault = 'fault' in sys.argv[1:]; f = 'tests/features_plan.py'; src = open(f).read(); tree = ast.parse(src, f)
def names(node, ctx): return {x.id for x in ast.walk(node) if isinstance(x, ast.Name) and isinstance(x.ctx, ctx)}
def binds(n):
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): return {n.name}
    if isinstance(n, (ast.Import, ast.ImportFrom)): return {(a.asname or a.name).split('.')[0] for a in n.names}
    if isinstance(n, (ast.Assign, ast.AnnAssign)): return {x for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) for x in names(t, ast.Store)}
    return set()
body = tree.body; WANT = ("a combi store's priced miss is no more", "a day whose every price is 0", "that house's hot water stays served", "is not heated on to the day", "1000 L")
goals = [i for i, n in enumerate(body) if isinstance(n, ast.Expr) and any(w in (ast.get_source_segment(src, n) or '') for w in WANT)]
need = set(); todo = [(i, names(body[i], ast.Load)) for i in goals]; need |= set(goals)
while todo:
    at, ns = todo.pop()
    for nm in ns:
        for i in range(at - 1, -1, -1):
            if nm in binds(body[i]) and not (isinstance(body[i], ast.Expr)):
                if i not in need: need.add(i); todo.append((i, names(body[i], ast.Load)))
                if not isinstance(body[i], ast.AugAssign): break
print = __import__('functools').partial(print, flush=True)
print('statements', len(need), 'goals', [body[i].lineno for i in goals])
from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp
if fault:
    real = dc.ship_charges
    def unheld(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running=None, *a, **k):
        from heatpump_optimizer import work
        if work.current().budget is None or planner.model.params.one_store: return dc.commit_charges(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
        return real(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running, *a, **k)
    dc.ship_charges = unheld
    for m in list(sys.modules.values()):
        if getattr(m, 'ship_charges', None) is real: m.ship_charges = unheld
m = types.ModuleType('__main__'); m.__file__ = os.path.abspath(f); g = m.__dict__; g['__name__'] = '__main__'; sys.modules['__main__'] = m; sys.argv = [f]
for i in sorted(need):
    try: exec(compile(ast.Module([body[i]], []), f, 'exec'), g)
    except Exception as e: print('skipped', body[i].lineno, repr(e)[:120])
for r in g['_cbs_cmp']: print('priced miss, full power, (worst miss K, tap at need, tap min, eff):', r)
