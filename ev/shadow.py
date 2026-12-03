import ast, sys, importlib.util
spec = importlib.util.spec_from_file_location("ffz", sys.argv[1] + "/dev/audit/harnesses/features_freeze.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def c(seam, frozen, plants="J = 0\n"):
    pt = ast.parse(plants)
    return sorted(b for n in m.copies(ast.parse(seam), [ast.parse(frozen), pt], frozenset(b for x in pt.body for b in m._binds(x))) for b in m._binds(n))
FR = "from a import X\n\n\ndef f():\n    def g(X):\n        return X\n    return X(), g\n"
print("inner-param shadow, alias (copy expected):", c("from a import X as Y\n\n\ndef f():\n    def g(X):\n        return X\n    return Y(), g\n", FR))
print("inner-param shadow, no alias (control):   ", c(FR, FR))
print("comprehension shadow, alias (copy expected):", c("from a import X as Y\n\n\ndef f():\n    return Y(), [X for X in range(3)]\n", "from a import X\n\n\ndef f():\n    return X(), [X for X in range(3)]\n"))
print("comprehension shadow, no alias (control):   ", c("from a import X\n\n\ndef f():\n    return X(), [X for X in range(3)]\n", "from a import X\n\n\ndef f():\n    return X(), [X for X in range(3)]\n"))
