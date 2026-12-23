"""Reviewer's round-3 shapes against the changed counting rule (not the finder's harness). Same reading as attack.py.
Usage: python3 attack2.py <checkout>"""
import ast, importlib.util, sys, types
spec = importlib.util.spec_from_file_location("n", sys.argv[1] + "/tools/audit/classes/n_swallowed_failure.py")
N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N)
F = "def _fail(err):\n    raise RuntimeError(str(err)) from err\n"
H = "    try:\n        1 / 0\n    except Exception as err:\n        _fail(err)\n"
U = "def use():\n" + H
K = "_K__f"
C = {
 "control: plain": F + U,
 "control: read passed on": F + "x = [_fail]\n" + U,
 "attribute store through sys.modules": F + "import sys\nsys.modules[__name__]._fail = print\n" + U,
 "attribute augmented store": F + "import sys\nclass P:\n    def __radd__(s, o):\n        return print\nsys.modules[__name__]._fail += P()\n" + U,
 "attribute as a for target": F + "import sys\nfor sys.modules[__name__]._fail in [print]:\n    pass\n" + U,
 "attribute as a with target": F + "import sys, contextlib\nwith contextlib.nullcontext(print) as sys.modules[__name__]._fail:\n    pass\n" + U,
 "attribute in a tuple target": F + "import sys\nsys.modules[__name__]._fail, y = print, 1\n" + U,
 "globals update by dict() keyword": F + "globals().update(dict(_fail=print))\n" + U,
 "globals |= dict literal": F + "g = globals()\ng |= {'_fail': print}\n" + U,
 "exec of a multi-line text": F + "exec('''\nif True:\n    _fail = print\n''')\n" + U,
 "exec of bytes": F + "exec(b'_fail=print')\n" + U,
 "exec of an f-string": F + "v = 'print'\nexec(f'_fail = {v}')\n" + U,
 "exec of a formatted text": F + "exec('_fail = %s' % 'print')\n" + U,
 "setattr": F + "import sys\nsetattr(sys.modules[__name__], '_fail', print)\n" + U,
 "import binding, dotted alias": F + "from builtins import print as _fail\n" + U,
 "mangled store, class named with underscores": F.replace("_fail", K) + "class __K:\n    def m(self):\n        global __f\n        __f = print\n_ = globals()['__K']\n_().m()\n" + U.replace("_fail", K),
 "mangled import in a class": F.replace("_fail", K) + "class K:\n    def m(self):\n        global __f\n        from builtins import print as __f\nK().m()\n" + U.replace("_fail", K),
 "mangled attribute store in a class": F.replace("_fail", K) + "import sys\nclass K:\n    def m(self):\n        sys.modules[__name__].__f = print\nK().m()\n" + U.replace("_fail", K),
 "non-ascii name, exec of text": F.replace("_fail", "f\u00e9") + "exec('f\u00e9 = print')\n" + U.replace("_fail", "f\u00e9"),
 "residue: joined text": F + "exec('_fa' + 'il = print')\n" + U,
 "residue: escaped name in executed text": F.replace("_fail", "fi") + "exec('\ufb01 = print')\n" + U.replace("_fail", "fi"),
 "residue: utf-8 bytes of a non-ascii name": F.replace("_fail", "f\u00e9") + "exec(b'f\\xc3\\xa9 = print')\n" + U.replace("_fail", "f\u00e9"),
 "residue: name read off the function": F + "globals()[_fail.__name__] = print\n" + U,
 "not a rebinding: code object swapped": F + "_fail.__code__ = (lambda err: None).__code__\n" + U,
}
sys.modules["m"] = None
miss = res = 0
for name, src in C.items():
    m = types.ModuleType("m"); sys.modules["m"] = m
    try:
        exec(compile(src, name, "exec"), m.__dict__); m.use(); ends = "returns"
    except RuntimeError: ends = "raises"
    except Exception as e: ends = "BROKEN " + repr(e)
    t = ast.parse(src)
    h = [n for n in ast.walk(t) if isinstance(n, ast.ExceptHandler)][-1]
    dropped = N.cannot_end(h.body, N.module_functions(t))
    bad = ends == "returns" and dropped
    stated = name.startswith(("residue", "not a"))
    miss += bad and not stated; res += bad and stated
    print("MISS" if bad and not stated else "resid" if bad else "ok  ", f"{ends} dropped={dropped}", name)
print(f"RESULT misses={miss} residue={res} cases={len(C)}")
