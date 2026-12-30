"""Run a check script statement by statement, so that a crash or an early exit does not hide what stands behind it.
    python through.py <script>      from the tree, PYTHONPATH=tests/hastub
Prints `CRASH <line> <error>` / `EXIT <line>` and goes on; `T <line> <s>` for statements over 5 s."""
import ast, sys, time, traceback, os
path = os.path.abspath(sys.argv[1]); sys.argv = [path]; sys.path.insert(0, os.path.dirname(path))
src = open(path).read(); tree = ast.parse(src, path)
import types
mod = types.ModuleType("__main__"); mod.__file__ = path; sys.modules["__main__"] = mod; g = mod.__dict__
future = [n for n in tree.body if isinstance(n, ast.ImportFrom) and n.module == "__future__"]
flags = 0
import __future__
for n in future:
    for a in n.names: flags |= getattr(__future__, a.name).compiler_flag
crashes = 0
for n in tree.body:
    t = time.time()
    try:
        exec(compile(ast.Module([n], []), path, "exec", flags=flags, dont_inherit=True), g)
    except SystemExit as e:
        print(f"EXIT {n.lineno} {e.code}", flush=True)
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt): raise
        crashes += 1
        tb = traceback.extract_tb(e.__traceback__)[-1]
        print(f"CRASH {n.lineno} {type(e).__name__}: {str(e)[:300]} at {os.path.basename(tb.filename)}:{tb.lineno}", flush=True)
    d = time.time() - t
    if d > 5: print(f"T {n.lineno} {d:.1f}", flush=True)
print(f"THROUGH crashes={crashes}")
