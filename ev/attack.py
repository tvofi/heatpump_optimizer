"""Reviewer's harness (not the finder's). Each module is RUN: does the handler return without raising?
Then the head's own predicate is asked, exactly as main() asks it, whether it would drop the handler.
MISS = returns at run time and is dropped. Third argument of cannot_end dropped for the new head. Usage: python3 attack.py <checkout>"""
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
 "delta: except-as at module level": F + "try:\n    1/0\nexcept Exception as _fail:\n    pass\ndef use():\n" + H,
 "delta: import as in a method via global": F + "class K:\n    def m(self):\n        global _fail\n        from builtins import print as _fail\nK().m()\ndef use():\n" + H,
 "delta: dotted import": F.replace("_fail","os") + "import os.path\nos = print\ndef use():\n" + H.replace("_fail","os"),
 "delta: walrus": F + "(_fail := print)\ndef use():\n" + H,
 "delta: for target": F + "for _fail in [print]:\n    pass\ndef use():\n" + H,
 "delta: with target": F + "import contextlib\nwith contextlib.nullcontext(print) as _fail:\n    pass\ndef use():\n" + H,
 "delta: class of the name": F + "class _fail:\n    def __init__(self, e):\n        pass\ndef use():\n" + H,
 "delta: match star": F + "match [print]:\n    case [*_fail]:\n        _fail = _fail[0]\ndef use():\n" + H,
 "delta: nonlocal": F + "def use():\n    _fail = print\n    def g():\n        nonlocal _fail\n        _fail = print\n    g()\n" + H,
 "delta: type parameter": F + "def use[_fail]():\n" + H,
 "delta: conditional second def": F + "if True:\n    def _fail(e):\n        pass\ndef use():\n" + H,
 "delta: setattr with the name": F + "import sys, types\nsetattr(types.SimpleNamespace(), '_fail', 1)\nglobals().__setitem__('_fail', print)\ndef use():\n" + H,
 "delta: globals().update keyword": F + "globals().update(_fail=print)\ndef use():\n" + H,
 "delta: attribute store on the module itself": F + "import types\nclass M(dict):\n    pass\nm = M()\nm.__dict__ = globals()\nm._fail = print\ndef use():\n" + H,
 "delta: computed name (stated residue)": F + "globals()['_' + 'fail'] = print\ndef use():\n" + H,
 "delta: exec of a source string": F + "exec('_fail = print')\ndef use():\n" + H,
 "delta: mangled global store in a class": F.replace("_fail","_K__f") + "class K:\n    def m(self):\n        global __f\n        __f = print\nK().m()\ndef use():\n" + H.replace("_fail","_K__f"),
 "delta: helper else branch returns": "def _fail(err):\n    if err:\n        raise err\n    else:\n        return\ndef use():\n    try:\n        1/0\n    except Exception as err:\n        err = None\n        _fail(err)\n",
 "delta: elif without else": "def _fail(err):\n    if err is None:\n        raise RuntimeError\n    elif err == 1:\n        raise RuntimeError\ndef use():\n" + H,
 "delta: helper while/break then raise": "def _fail(err):\n    while True:\n        try:\n            raise err\n        except Exception:\n            break\ndef use():\n" + H,
 "round 3: exec of bytes": F + "exec(b'_fail = print')\ndef use():\n" + H,
 "round 3: exec of an f-string": F + "exec(f'_fail = {'print'}')\ndef use():\n" + H,
 "round 3: star import inside a try": F.replace("_fail","fail") + "try:\n    from elsewhere import *\nexcept ImportError:\n    pass\ndef use():\n" + H.replace("_fail","fail"),
 "round 3: module attribute, augmented": F + "import types\nclass M:\n    pass\nm = M()\nm.__dict__ = globals()\nfor m._fail in [print]:\n    pass\ndef use():\n" + H,
 "round 3: lambda parameter helper": F + "def use():\n    (lambda _fail: None)(1)\n    _fail = print\n" + H,
 "round 3: control, docstring names another word": F.replace("    raise", "    'a _failure is raised'\n    raise") + "def use():\n" + H,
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
        dropped |= N.cannot_end(h.body, N.module_functions(t))
    miss += ends and dropped
    print("MISS" if ends and dropped else "ok  ", f"ends_without_raise={ends!s:5} dropped={dropped!s:5}", name)
print("RESULT misses=%d cases=%d" % (miss, len(C)))
