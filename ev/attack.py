import ast, importlib.util, sys
root = sys.argv[1]
spec = importlib.util.spec_from_file_location("ffz", f"{root}/dev/audit/harnesses/features_freeze.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def cp(seam, frozen, plants="J = 0\n"):
    pt = ast.parse(plants)
    return sorted(b for n in m.copies(ast.parse(seam), [ast.parse(frozen), pt],
                  frozenset(b for s in pt.body for b in m._binds(s))) for b in m._binds(n))
cases = {
 "prior: inner param shadow, aliased": ("from a import X as Y\n\ndef f():\n    def g(X):\n        return X\n    return Y(), g\n",
                                       "from a import X\n\ndef f():\n    def g(X):\n        return X\n    return X(), g\n", ["f"]),
 "prior: comprehension shadow, aliased": ("from a import X as Y\n\ndef f():\n    return Y(), [X for X in range(3)]\n",
                                         "from a import X\n\ndef f():\n    return X(), [X for X in range(3)]\n", ["f"]),
 "control: comprehension shadow, other origin": ("from b import X as Y\n\ndef f():\n    return Y(), [X for X in range(3)]\n",
                                         "from a import X\n\ndef f():\n    return X(), [X for X in range(3)]\n", []),
 "class body read-before-bind (LOAD_NAME), aliased": ("from a import X as Y\n\nclass C:\n    Z = Y\n    X = 1\n",
                                         "from a import X\n\nclass C:\n    Z = X\n    X = 1\n", ["C"]),
 "method under class binding, aliased": ("from a import X as Y\n\nclass C:\n    X = 1\n    def m(self):\n        return Y\n",
                                         "from a import X\n\nclass C:\n    X = 1\n    def m(self):\n        return X\n", ["C"]),
 "nested comp in class, aliased": ("from a import X as Y\n\nclass C:\n    X = 1\n    L = [Y for _ in range(2)]\n",
                                         "from a import X\n\nclass C:\n    X = 1\n    L = [X for _ in range(2)]\n", ["C"]),
 "deep nesting global decl, aliased": ("from a import X as Y\n\ndef f():\n    X = 0\n    def g():\n        global Y\n        return Y\n    return g\n",
                                         "from a import X\n\ndef f():\n    X = 0\n    def g():\n        global X\n        return X\n    return g\n", ["f"]),
 "attr chain module-as vs from": ("import pkg.mod as _M\n\ndef f():\n    return _M.X.y.z()\n",
                                  "from pkg.mod import X\n\ndef f():\n    return X.y.z()\n", ["f"]),
 "try/except name at top-level def": ("from a import X as Y\n\ndef f():\n    try:\n        return Y\n    except Exception as X:\n        return X\n",
                                      "from a import X\n\ndef f():\n    try:\n        return X\n    except Exception as X:\n        return X\n", ["f"]),
}
bad = 0
for k, (s, fr, want) in cases.items():
    got = cp(s, fr)
    ok = got == want
    bad += not ok
    print(f"{'ok  ' if ok else 'DIFF'} {k}: got={got} want={want}")
print(f"RESULT attack cases={len(cases)} differing={bad}")
