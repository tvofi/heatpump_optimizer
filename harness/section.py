"""section.py <test file> <text in a section header or check> [n before]: imports and defs of the whole file, then only the statements of the sections holding the text. cwd = tree."""
import ast, sys, os, types, traceback
f, pat = sys.argv[1:3]; sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; src = open(f).read(); L = src.splitlines(); sys.argv = [f]
B = ast.parse(src, f).body; sec = [i for i, n in enumerate(B) if 'R.section(' in '\n'.join(L[n.lineno-1:n.end_lineno]) and isinstance(n, ast.Expr)]
hit = [i for i, n in enumerate(B) if pat in '\n'.join(L[n.lineno-1:n.end_lineno])]; keep = set()
for i in hit:
    a = max([s for s in sec if s <= i] or [0]); z = min([s for s in sec if s > i] or [len(B)]); keep |= set(range(a, z))
m = types.ModuleType('__main__'); sys.modules['__main__'] = m; g = m.__dict__; g['__file__'] = os.path.abspath(f); g['__name__'] = '__main__'
for i, n in enumerate(B):
    if i in keep or isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) or (isinstance(n, ast.Assign) and i < min(keep) and n.end_lineno - n.lineno < 6 and not any(isinstance(q, ast.Call) and 'solve' in ast.dump(q) for q in ast.walk(n))):
        try: exec(compile(ast.Module([n], []), f, 'exec'), g)
        except BaseException as e:
            if i in keep: print(f'STOP {f}:{n.lineno} {type(e).__name__}: {str(e)[:160]}')
