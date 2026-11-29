import ast, importlib.util, sys
sp = importlib.util.spec_from_file_location("ff", "dev/audit/harnesses/features_freeze.py"); ff = importlib.util.module_from_spec(sp); sp.loader.exec_module(ff)
def c(seam, plants="K = 1\n\n\ndef f():\n    return K\n", frozen=""):
    pt = ast.parse(plants)
    return sorted(b for n in ff.copies(ast.parse(seam), [ast.parse(frozen), pt], frozenset(b for m in pt.body for b in ff._binds(m))) for b in ff._binds(n))
print("renamed copy g of f:", c("from plants import K\n\ndef g():\n    return K\n"))
print("copy inside try:", c("from plants import K\ntry:\n    def f():\n        return K\nexcept Exception:\n    pass\n"))
print("augmented global via attribute (K.x read):", c("from plants import K\n\ndef f():\n    return K\n"))
print("copy whose read is shadowed later by own def K:", c("from plants import K\n\ndef f():\n    return K\n\ndef K():\n    pass\n"))
