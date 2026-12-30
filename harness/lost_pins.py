"""lost_pins.py <repo> ; cwd = tree under test. The pin functions of tests/guard_pins.py at a5b4956115 that hold names gone at the head, called one by one on this tree's product code."""
import sys, re, subprocess, types, os, traceback, ast, logging
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; logging.disable(logging.CRITICAL)
repo = sys.argv[1]; src = subprocess.run(['git', '-C', repo, 'show', 'a5b4956115:tests/guard_pins.py'], capture_output=True, text=True).stdout
m = types.ModuleType('gp_base'); m.__file__ = os.path.abspath('tests/guard_pins.py'); sys.modules['gp_base'] = m
exec(compile(src, 'guard_pins@a5b4956115', 'exec'), m.__dict__)
now = open('tests/guard_pins.py').read(); tree = ast.parse(src); n = {}
for f in tree.body:
    if isinstance(f, ast.FunctionDef):
        lost = [x for x in re.findall(r'"((?:batch-e-36|v13 )[^"]+)"', ast.get_source_segment(src, f)) if x not in now]
        if not lost or f.name == 'main': continue
        g = dict(m.__dict__); bad = []
        for st in f.body:  # statement by statement: one that needs deleted code is named, the rest go on
            if isinstance(st, ast.Return): continue
            try: exec(compile(ast.Module([st], []), 'guard_pins@', 'exec'), g)
            except BaseException as e: bad.append((st.lineno, type(e).__name__, str(e)[:110]))
        dicts = [d for d in ast.walk(f) if isinstance(d, ast.Dict)]; seen = set()
        subs = {t.slice.value: a.value for a in ast.walk(f) if isinstance(a, ast.Assign) for t in a.targets if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant)}
        for d in dicts: subs.update({k.value: v for k, v in zip(d.keys, d.values) if isinstance(k, ast.Constant)})
        for b in bad: print('needs changed code', f.name, *b)
        for x in lost:
            if x not in subs: print('not found', '|', x); continue
            try: r = 'holds' if eval(compile(ast.Expression(subs[x]), 'x', 'eval'), g) else 'FAILS'
            except BaseException as e: r = 'cannot run: ' + str(e)[:90]
            print(r, '|', x)
