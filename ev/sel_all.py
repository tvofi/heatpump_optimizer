"""sel_all.py CLOSURE_PY OUT: for every tracked file, the scripts the scoped gate picks for a change to it alone."""
import importlib.util
import json
import subprocess
import sys

spec = importlib.util.spec_from_file_location("closure_under_test", sys.argv[1])
m = importlib.util.module_from_spec(spec)
sys.modules["closure_under_test"] = m
spec.loader.exec_module(m)
files = [f for f in subprocess.check_output(["git", "-C", str(m.ROOT), "ls-files"], text=True).splitlines()
         if f.startswith(("dev/governance/", "dev/audit/config/", "dev/audit/rca/"))]
files += ["dev/governance/config/new_file.json", "dev/governance/roles/new.md", "dev/governance/rules/new.md", "SECURITY.md", "LICENSE"]
out = {}
for f in files:
    p = m.select([f])
    out[f] = [p["mode"], sorted(p["run"]), m.is_inert(f)]
json.dump(out, open(sys.argv[2], "w"), indent=0, sort_keys=True)
print(len(out), "files")
