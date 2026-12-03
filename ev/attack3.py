"""Delta attacks on _class_read (a530d0e78b). argv: tree. Seam aliases a.X as Y; frozen spells X.
want ['C'] = the seam statement is semantically the frozen one (a copy); [] = it is not, or the rule leaves it as written."""
import ast, importlib.util, sys
root = sys.argv[1]
spec = importlib.util.spec_from_file_location("ffz", f"{root}/dev/audit/harnesses/features_freeze.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def cp(seam, frozen, plants="J = 0\n"):
    pt = ast.parse(plants)
    return sorted(b for n in m.copies(ast.parse(seam), [ast.parse(frozen), pt],
                  frozenset(b for s in pt.body for b in m._binds(s))) for b in m._binds(n))
def pair(s, f, mod="a"):
    return (f"from {mod} import X as Y\n\n" + s, "from a import X\n\n" + f)
C = lambda body: "class C:\n" + "".join("    " + l + "\n" for l in body.split("\n"))
cases = [
 # read after unconditional class binding: frozen reads class X, seam reads a.X -> not a copy
 ("after bind (false-positive direction)", C("X = 1\nZ = Y"), C("X = 1\nZ = X"), "a", []),
 ("del then read: module again", C("X = 1\ndel X\nZ = Y"), C("X = 1\ndel X\nZ = X"), "a", ["C"]),
 ("decorator before def binding", C("@Y\ndef X(self):\n    pass"), C("@X\ndef X(self):\n    pass"), "a", ["C"]),
 ("default before def binding", C("def X(self, a=Y):\n    pass"), C("def X(self, a=X):\n    pass"), "a", ["C"]),
 ("nested class base before binding", C("class X(Y):\n    pass"), C("class X(X):\n    pass"), "a", ["C"]),
 ("tuple target value first", C("X, W = Y, 1"), C("X, W = X, 1"), "a", ["C"]),
 ("annassign value first", C("X: int = Y"), C("X: int = X"), "a", ["C"]),
 ("bare annassign does not bind", C("X: int\nZ = Y"), C("X: int\nZ = X"), "a", ["C"]),
 ("augassign value reads module", C("X = Y\nX += Y"), C("X = X\nX += X"), "a", []),
 ("import in class binds", C("from b import X\nZ = Y"), C("from b import X\nZ = X"), "a", []),
 ("conditional binding: as written", C("if J:\n    X = 1\nZ = Y"), C("if J:\n    X = 1\nZ = X"), "a", []),
 ("conditional, other origin control", C("if J:\n    X = 1\nZ = Y"), C("if J:\n    X = 1\nZ = X"), "b", []),
 ("identical text, conditional, other origin", "from b import X\n\n" + C("if J:\n    X = 1\nZ = X"), None, "b", []),
 ("for-loop iterable (looped binding: as written)", C("for X in Y:\n    pass"), C("for X in X:\n    pass"), "a", []),
 ("lambda in class after bind reads module", C("X = 1\nf = lambda: Y"), C("X = 1\nf = lambda: X"), "a", ["C"]),
 ("rebind after read: two classes", C("Z = Y\nX = 2\nW = X"), C("Z = X\nX = 2\nW = X"), "a", ["C"]),
]
rt = {}
for src in ["class C:\n    X = 1\n    del X\n    Z = X\n", "class C:\n    X, W = X, 1\n", "class C:\n    X: int = X\n", "class C:\n    X: int\n    Z = X\n", "class C:\n    X = 1\n    f = lambda: X\n"]:
    ns = {"X": "module"}; exec(src, ns); c = ns["C"]
    print("runtime", repr(src), {k: v for k, v in vars(c).items() if k in ("Z", "X", "W")}, (c.f() if hasattr(c, "f") else ""))
bad = 0
for name, s, f, mod, want in cases:
    if f is None:  # identical text, frozen imports from a
        got = cp(s, "from a import X\n\n" + s.split("\n\n", 1)[1])
    else:
        got = cp(*pair(s, f, mod))
    ok = got == want; bad += not ok
    print(f"{'ok  ' if ok else 'DIFF'} {name}: got={got} want={want}")
print(f"RESULT attack3 cases={len(cases)} differing={bad}")
