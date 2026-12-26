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
         if f.startswith(("dev/","docs/"))]
files += ["dev/governance/config/new_file.json", "dev/governance/roles/new.md", "dev/governance/rules/new.md", "SECURITY.md", "LICENSE"]
seen = {}
for f in files:
    seen.setdefault("/".join(f.split("/")[:-1]), f)
keep = [f for f in files if f.startswith("dev/governance/config/")]
files = [f for f in seen.values() if f.count("/") < 5] + keep
out = {}
for f in files:
    p = m.affected([f])
    out[f] = [p["case"], sorted(p["rederive"]), m.is_inert(f)]
json.dump(out, open(sys.argv[2], "w"), indent=0, sort_keys=True)
print(len(out), "files")
