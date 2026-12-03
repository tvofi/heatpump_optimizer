import ast, importlib.util, sys
root = sys.argv[1]
spec = importlib.util.spec_from_file_location("ffz", f"{root}/dev/audit/harnesses/features_freeze.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def cp(seam, frozen, plants="J = 0\n"):
    pt = ast.parse(plants)
    return sorted(b for n in m.copies(ast.parse(seam), [ast.parse(frozen), pt],
                  frozenset(b for s in pt.body for b in m._binds(s))) for b in m._binds(n))
def pair(body_seam, body_frozen, mod="a"):
    return (f"from {mod} import X as Y\n\n" + body_seam, "from a import X\n\n" + body_frozen)
cases = {
 "class body `X = X` idiom": (*pair("class C:\n    X = Y\n", "class C:\n    X = X\n"), ["C"]),
 "class body `X = X` idiom, other origin (control)": (*pair("class C:\n    X = Y\n", "class C:\n    X = X\n", "b"), []),
 "class body augmented `X += 1`": (*pair("class C:\n    X = Y\n    X += 1\n", "class C:\n    X = X\n    X += 1\n"), ["C"]),
 "class body read then def X": (*pair("class C:\n    Z = Y\n    def X(self):\n        pass\n", "class C:\n    Z = X\n    def X(self):\n        pass\n"), ["C"]),
 "def in class: annotation scope sees class X (type params)": (*pair("class C:\n    X = 1\n    def m[T](self, a: X) -> T:\n        pass\n", "class C:\n    X = 1\n    def m[T](self, a: X) -> T:\n        pass\n"), ["C"]),
}
# runtime truth for the class idiom
ns = {"X": "module"}
exec("class C:\n    Z = X\n    X = 1\n", ns); print("runtime: class body read-before-bind reads", repr(ns["C"].Z))
bad = 0
for k, (s, fr, want) in cases.items():
    got = cp(s, fr); ok = got == want; bad += not ok
    print(f"{'ok  ' if ok else 'DIFF'} {k}: got={got} want={want}")
print(f"RESULT attack2 cases={len(cases)} differing={bad}")
