"""Run a flat test script statement by statement: an exception is told and the next statement runs."""
import ast, sys, traceback, os
p = sys.argv[1]; sys.argv = sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(p)))
src = open(p).read(); tree = ast.parse(src, p)
import types
m = types.ModuleType("__main__"); m.__file__ = os.path.abspath(p); sys.modules["__main__"] = m; g = m.__dict__
import __future__
n = 0
for node in tree.body:
    try:
        exec(compile(ast.Module([node], []), p, "exec", flags=__future__.annotations.compiler_flag, dont_inherit=True), g)
    except SystemExit as e:
        print("EXIT", node.lineno, e.code, flush=True)
    except BaseException as e:
        n += 1
        tb = traceback.extract_tb(e.__traceback__)[-1]
        print("RAISED", node.lineno, type(e).__name__, str(e)[:160], "at", os.path.basename(tb.filename), tb.lineno, flush=True)
print("STATEMENTS RAISED", n)
