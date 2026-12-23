"""Second reviewer's cases, not in attack.py: each module is RUN, then the head's predicate is asked. MISS = returns and is dropped.
Usage: python3 attack2.py <checkout>"""
import ast, importlib.util, sys
s = importlib.util.spec_from_file_location("n", sys.argv[1] + "/tools/audit/classes/n_swallowed_failure.py")
N = importlib.util.module_from_spec(s); s.loader.exec_module(N)
F = "def _fail(err):\n    raise RuntimeError(str(err)) from err\n"
H = "    try:\n        1 / 0\n    except Exception as err:\n        _fail(err)\n"
U = "def use():\n"
C = {
 "control: plain (must be dropped)": F + U + H,
 "control: annotated def, reads elsewhere (must be dropped)": F + "x = [_fail]\n" + U + H,
 "del then builtins fallback": "import builtins\nbuiltins._fail = print\n" + F + "del _fail\n" + U + H,
 "comprehension walrus": F + "[(_fail := f) for f in [print]]\n" + U + H,
 "augmented assignment": "class A:\n    def __radd__(s, o): return print\n" + F + "_fail += A()\n" + U + H,
 "tuple/star target": F + "a, *_fail = 1, print\n_fail = _fail[0]\n" + U + H,
 "type alias of the name": F + "type _fail = int\n" + U + H,
 "annotated assignment": F + "_fail: object = print\n" + U + H,
 "import module as name": F + "import builtins as _fail\n_fail = _fail.print\n" + U + H,
 "handler: suppress around the call": "import contextlib\n" + F + U + H.replace("        _fail(err)", "        with contextlib.suppress(Exception):\n            _fail(err)"),
 "handler: inner try around the call": F + U + H.replace("        _fail(err)", "        try:\n            _fail(err)\n        except Exception:\n            pass"),
 "handler: call under a short circuit": F + U + H.replace("_fail(err)", "err is None and _fail(err)"),
 "handler: call in a conditional expression": F + U + H.replace("_fail(err)", "_fail(err) if err is None else None"),
 "handler: call inside a lambda": F + U + H.replace("_fail(err)", "lambda: _fail(err)"),
 "handler: loop of zero steps": F + U + H.replace("        _fail(err)", "        for _ in ():\n            _fail(err)"),
 "handler: if with return": F + U + H.replace("        _fail(err)", "        if err:\n            return\n        _fail(err)"),
 "helper: raise in a zero-step loop": "def _fail(err):\n    for _ in ():\n        raise err\n" + U + H,
 "helper: raise in an uncalled nested def": "def _fail(err):\n    def g():\n        raise err\n" + U + H,
 "helper: raise in a match case": "def _fail(err):\n    match err:\n        case int():\n            raise err\n" + U + H,
 "helper: mutual recursion caught": "def _a(e):\n    try:\n        _fail(e)\n    except RecursionError:\n        pass\ndef _fail(e):\n    _a(e)\n" + U + H,
 "helper: method of the same name called by attribute": F + "class K:\n    def _fail(self, e): pass\n" + U + H.replace("_fail(err)", "K()._fail(err)"),
 "helper only defined under an if": "if True:\n    def _fail(e): pass\n" + U + H,
 "generator expression only (still raises)": "def _fail(err):\n    (x for x in ())\n    raise err\n" + U + H,
 "finally: return outside the handler, helper call": F + U + H + "    finally:\n        return\n",
 "finally: return outside the handler, literal raise (same seam on main)": F + U + H.replace("_fail(err)", "raise") + "    finally:\n        return\n",
}
miss = 0
for name, src in C.items():
    ns = {"__name__": "m"}
    try: exec(compile(src, name, "exec"), ns); ns["use"](); ends = True
    except Exception: ends = False
    t = ast.parse(src); d = N.module_functions(t)
    use = next(n for n in ast.walk(t) if isinstance(n, ast.FunctionDef) and n.name == "use")
    h = next(n for n in ast.walk(use) if isinstance(n, ast.ExceptHandler))
    drop = N.cannot_end(h.body, d); m = ends and drop; miss += m
    print("MISS" if m else "ok  ", f"returns={ends!s:5} dropped={drop!s:5}", name)
print(f"RESULT misses={miss} cases={len(C)}")
