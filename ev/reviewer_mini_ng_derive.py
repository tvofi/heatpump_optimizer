# Reviewer-built: runs entities.py's derivation-rule check block (the `try:` holding `import pkg2` to its R.check) verbatim.
from pathlib import Path
import sys, pathlib, tempfile as _tempfile, subprocess, json, re, os, importlib.util as _cig_util
sys.path.insert(0, "tests")
src = pathlib.Path("tests/entities.py").read_text().splitlines()
k = next(i for i,l in enumerate(src) if "'from pkg.deep import x\\nimport pkg2\\n'," in l)
s = max(i for i in range(k) if src[i] == "try:")
e = next(i for i in range(k, len(src)) if src[i] == ")")
class _R:
    ok = True
    def check(self, name, cond, detail=""):
        print(("ok   " if cond else "FAIL ") + name + " :: " + str(detail)[:300]); self.ok &= bool(cond)
R = _R()
_ng_spec = _cig_util.spec_from_file_location("nightly_gate", "tools/ci/nightly_gate.py"); _ng = _cig_util.module_from_spec(_ng_spec); _ng_spec.loader.exec_module(_ng)
exec(compile("\n".join(src[s:e+1]), "entities-block", "exec"))
sys.exit(0 if R.ok else 1)
