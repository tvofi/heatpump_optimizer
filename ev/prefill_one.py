import sys, runpy, pathlib
root = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(root / "tests"))
sys.argv = [str(root / "tests/doc_claims.py")]
import importlib.util
spec = importlib.util.spec_from_file_location("doc_claims", root / "tests/doc_claims.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.check_prefill_fault_hold()
r = m.R
print({k: v for k, v in vars(r).items() if isinstance(v, (int, list)) and not isinstance(v, bool)} )
