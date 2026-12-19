# Counts plants.py docstring facts the code under them contradicts:
# (a) duty letters _pa_result's code branches on that its docstring's letter list omits;
# (b) endpoints of the winter_cold span _hp_learned_derate's docstring states that differ from
#     profiles.weather("winter_cold")'s executed min/max outdoor temperature.
import sys, ast, re, datetime as d
sys.path.insert(0, 'tests')
path = sys.argv[1] if len(sys.argv) > 1 else 'tests/plants.py'
tree = ast.parse(open(path).read())
fn = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
pa = fn['_pa_result']; doc = ast.get_docstring(pa)
said = set(re.findall(r"'(.)'", doc))
used = set()
for n in ast.walk(pa):
    if isinstance(n, ast.Compare) and isinstance(n.ops[0], (ast.In, ast.Eq)):
        for c in n.comparators:
            if isinstance(c, ast.Constant) and isinstance(c.value, str): used |= set(c.value)
bad = len(used - said)
import profiles
t = profiles.weather('winter_cold', d.datetime(2025, 1, 13))[0]
lo, hi = map(float, re.search(r'\((-?\d+) to (-?\d+) degC', ast.get_docstring(fn['_hp_learned_derate'])).groups())
bad += (round(float(t.min())) != lo) + (round(float(t.max())) != hi)
print(bad)
