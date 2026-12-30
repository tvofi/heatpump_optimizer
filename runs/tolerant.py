"""Run features.py one top-level statement at a time; report and pass over a statement that raises."""
import ast, sys, time, traceback, types
path = sys.argv[1]; sys.argv = [path]
src = open(path).read(); tree = ast.parse(src, path)
m = types.ModuleType("__main__"); m.__file__ = path; sys.modules["__main__"] = m
g = m.__dict__; g["__builtins__"] = __builtins__
import __future__
n = 0
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
for s in tree.body:
    t = time.time()
    try:
        exec(compile(ast.Module([s], []), path, "exec", __future__.annotations.compiler_flag), g)
    except SystemExit: raise
    except BaseException as e:
        n += 1
        print(f"@@CRASH {n} line {s.lineno}-{s.end_lineno}: {type(e).__name__}: {e}", flush=True)
        tb = traceback.extract_tb(e.__traceback__)
        for f in tb[1:]: print(f"@@    {f.filename.split('/w')[-1]}:{f.lineno} {f.name}: {f.line}", flush=True)
    d = time.time() - t
    if d > 5: print(f"@@SLOW line {s.lineno}-{s.end_lineno} {d:.0f}s", flush=True)
