"""run_on.py tests/<file>.py ; cwd = tree. Runs every top-level statement of a test file; a statement that raises is named and the file goes on.
So checks standing behind a stop are seen. NameErrors after a stop may only be that stop's echo."""
import ast, sys, os, traceback
f = sys.argv[1]; sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; sys.argv = [f]
src = open(f).read(); g = {'__name__': '__main__', '__file__': os.path.abspath(f), '__builtins__': __builtins__}
import types; m = types.ModuleType('__main__'); m.__dict__.update(g); sys.modules['__main__'] = m; g = m.__dict__
stops = 0
for n in ast.parse(src, f).body:
    try: exec(compile(ast.Module([n], []), f, 'exec'), g)
    except SystemExit as e: print('EXIT', e.code); break
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt): raise
        tb = [x.lineno for x in traceback.extract_tb(e.__traceback__) if x.filename.endswith(f)]
        stops += 1; print(f'STOP {f}:{n.lineno} at {tb} {type(e).__name__}: {str(e)[:200]}', flush=True)
print('STOPS', stops)
