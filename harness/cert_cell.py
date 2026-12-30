"""cert_cell.py <name part>; cwd = tree. The certificate loop of tests/optimality.py over the cells whose name holds <name part>."""
import ast, sys, os, types
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; want = sys.argv[1].split('|'); f = 'tests/optimality.py'; src = open(f).read(); t = ast.parse(src, f)
m = types.ModuleType('__main__'); m.__file__ = os.path.abspath(f); sys.modules['__main__'] = m; sys.argv = [f]; g = m.__dict__
for n in t.body:
    s = ast.get_source_segment(src, n) or ''
    if isinstance(n, ast.For) and '_CERT_CELLS' in (ast.get_source_segment(src, n.iter) or ''):
        n.iter = ast.parse(f"[x for x in ({ast.get_source_segment(src, n.iter)}) if ('dhw' if x[0] else 'space', 'two' if x[1] else 'one', x[2], x[3]) == tuple({want!r})]", mode='eval').body
        exec(compile(ast.fix_missing_locations(ast.Module([n], [])), f, 'exec'), g); break
    if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef, ast.Assign, ast.AnnAssign)):
        try: exec(compile(ast.Module([n], []), f, 'exec'), g)
        except Exception as e: print('skipped', n.lineno, repr(e)[:80])
