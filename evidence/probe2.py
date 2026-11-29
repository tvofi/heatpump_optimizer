import ast, importlib.util, sys
sp = importlib.util.spec_from_file_location("ff", "dev/audit/harnesses/features_freeze.py"); ff = importlib.util.module_from_spec(sp); sp.loader.exec_module(ff)
def c(seam, plants, frozen=""):
    pt = ast.parse(plants)
    return sorted(b for n in ff.copies(ast.parse(seam), [ast.parse(frozen), pt], frozenset(b for m in pt.body for b in ff._binds(m))) for b in ff._binds(n))
print("R10 param shadows seam's own K:", c("K = 2\n\ndef f(K):\n    return K\n", "K = 1\n\ndef f(K):\n    return K\n"))
print("R13 local shadows seam's own K:", c("K = 2\n\ndef f():\n    K = 3\n    return K\n", "K = 1\n\ndef f():\n    K = 3\n    return K\n"))
print("R12 import os.path vs import os:", c("import os.path\n\ndef f():\n    return os.sep\n", "import os\n\ndef f():\n    return os.sep\n"))
