"""Run one marked tail of tests/features_actuation.py: every import, def and call-free setup before it, then the tail as it is."""
import ast
import logging
import pathlib
import sys
import time

src = pathlib.Path("tests/features_actuation.py").read_text()
mark = src[:src.index("# A crash runs no unload and no stop job")].count("\n") + 1
logging.disable(logging.CRITICAL)
SLOW = ("asyncio.run(", "_af_try(", "_lc_run(", "_rb_run(", "R.check(", "sys.exit(", "aio.run(", "_run(")
g = {"__name__": "__main__", "__file__": str(pathlib.Path("tests/features_actuation.py").resolve())}
bad = 0
for node in ast.parse(src).body:
    if node.lineno in (4366, 4490):
        continue  # slow, and nothing after the mark reads it
    text = ast.get_source_segment(src, node) or ""
    head = node.lineno < mark
    if head and not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)) and (
            isinstance(node, (ast.Expr, ast.For, ast.With, ast.Try)) or any(s in text for s in SLOW)):
        continue
    t0 = time.time()
    try:
        exec(compile(ast.Module([node], []), "fa", "exec"), g)
    except SystemExit as e:
        print("EXIT", e)
    except Exception as e:  # noqa: BLE001
        if head:
            bad += 1
        else:
            print("ERR", node.lineno, repr(e)[:300])
    if time.time() - t0 > 3:
        print("slow", node.lineno, round(time.time() - t0))
print("skipped for an error", bad)
