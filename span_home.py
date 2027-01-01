import importlib.util,sys
from pathlib import Path
r=Path(sys.argv[1]); sys.path[:0]=[str(r/"tests")]
s=importlib.util.spec_from_file_location("ff",r/"dev/audit/harnesses/features_freeze.py"); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
print(r.name, m.tree_refusals(r))
