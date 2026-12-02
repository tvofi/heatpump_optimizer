import ast, sys, importlib.util
spec = importlib.util.spec_from_file_location("ffz", sys.argv[1] + "/dev/audit/harnesses/features_freeze.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def c(seam, frozen, plants="J = 0\n"):
    pt = ast.parse(plants)
    return sorted(b for n in m.copies(ast.parse(seam), [ast.parse(frozen), pt], frozenset(b for x in pt.body for b in m._binds(x))) for b in m._binds(n))
F = "\n\ndef f():\n    return {}\n"
cases = {
 "from-pkg-import-mod vs import pkg.mod (same)": c("import pkg.mod\n"+F.format("pkg.mod.X()"), "from pkg import mod\n"+F.format("mod.X()")),
 "from-pkg-import-mod vs import pkg.other (diff)": c("import pkg.other\n"+F.format("pkg.other.X()"), "from pkg import mod\n"+F.format("mod.X()")),
 "seam alias of other module same attr (diff)": c("from q import X as Y\n"+F.format("Y()"), "from a import X\n"+F.format("X()")),
 "plants import aliased, frozen reads other origin (diff)": c("from plants import J as Y\n"+F.format("Y"), "from a import J\n"+F.format("J"), plants="J = 0\n"),
 "nested local shadow (same)": c("from a import X as Y\n\n\ndef f():\n    def g(Y):\n        return Y\n    return Y, g\n", "from a import X\n\n\ndef f():\n    def g(X):\n        return X\n    return X, g\n"),
}
for k, v in cases.items(): print(f"{k}: {v}")
