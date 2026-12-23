"""Reviewer's harness (not the finder's). Each module is RUN: does the handler return without raising?
Then the head's own predicate is asked, exactly as main() asks it, whether it would drop the handler.
MISS = returns at run time and is dropped. Usage: python3 attack.py <checkout>"""
import ast, asyncio, importlib.util, sys, types
spec = importlib.util.spec_from_file_location("n", sys.argv[1] + "/tools/audit/classes/n_swallowed_failure.py")
N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N)
ext = types.ModuleType("elsewhere"); ext.fail = lambda err: None; sys.modules["elsewhere"] = ext
F = "def _fail(err):\n    raise RuntimeError(str(err)) from err\n"
H = "    try:\n        1 / 0\n    except Exception as err:\n        _fail(err)\n"
C = {
 "control: plain raising helper": F + "def use():\n" + H,
 "control: global in a top-level function": F + "def swap():\n    global _fail\n    _fail = print\nswap()\ndef use():\n" + H,
 "control: parameter": F + "def use(_fail=lambda e: None):\n" + H,
 "global in a method": F + "class K:\n    def swap(self):\n        global _fail\n        _fail = lambda e: None\nK().swap()\ndef use():\n" + H,
 "global in a nested function": F + "def outer():\n    def swap():\n        global _fail\n        _fail = lambda e: None\n    swap()\nouter()\ndef use():\n" + H,
 "star import after the def": F.replace("_fail", "fail") + "from elsewhere import *\ndef use():\n" + H.replace("_fail", "fail"),
 "module-level match capture": F + "match (lambda e: None):\n    case _fail:\n        pass\ndef use():\n" + H,
 "match capture in the caller": F + "def use(f=lambda e: None):\n    match f:\n        case _fail:\n            pass\n" + H,
 "match star capture in the caller": F + "def use():\n    class L(list):\n        pass\n    match {'a': 1}:\n        case {**_fail}:\n            pass\n    try:\n        1 / 0\n    except Exception as err:\n        return 1 if False else _fail\n",
 "handler in a class body whose class binds the name": F + "def use():\n    pass\nclass K:\n    _fail = lambda e: None\n" + H,
 "handler in a class body, name bound by a method def": F + "def use():\n    pass\nclass K:\n    def _fail(e):\n        pass\n" + H,
 "handler in a nested class body, name bound by a method def": F + "def use():\n    pass\nif True:\n    class K:\n        def _fail(e):\n            pass\n" + "".join("    " + l + "\n" for l in H.splitlines()),
 "generator by a yield in a nested def's default": "def _fail(err):\n    if err:\n        def inner(x=(yield)):\n            pass\n    raise err\ndef use():\n" + H,
 "helper: finally returns": "def _fail(err):\n    try:\n        raise err\n    finally:\n        return\ndef use():\n" + H,
 "helper: raise caught, then falls off": "def _fail(err):\n    try:\n        raise err\n    except Exception:\n        pass\ndef use():\n" + H,
 "helper: helper's own name shadowed": F + "def g(err, _fail=print):\n    _fail(err)\ndef use():\n" + H.replace("_fail(", "g("),
 "helper: match with a return": "def _fail(err):\n    match err:\n        case _:\n            return\n    raise err\ndef use():\n" + H,
}
miss = 0
for name, src in C.items():
    ns = {"__name__": "m"}
    try:
        exec(compile(src, name, "exec"), ns); ns["use"](); ends = True
    except Exception as e:
        ends = False
    t = ast.parse(src)
    dropped = False
    for h in (n for n in ast.walk(t) if isinstance(n, ast.ExceptHandler)):
        if src.count("except Exception:") and h.name is None: continue
        around = [f for f in ast.walk(t) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.lineno <= h.lineno <= f.end_lineno]
        dropped |= N.cannot_end(h.body, N.module_functions(t), set().union(*map(N.bound_names, around)))
    miss += ends and dropped
    print("MISS" if ends and dropped else "ok  ", f"ends_without_raise={ends!s:5} dropped={dropped!s:5}", name)
print("RESULT misses=%d cases=%d" % (miss, len(C)))
