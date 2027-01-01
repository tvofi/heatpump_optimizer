"""Wrapper for leave-one-out: prints the items behind the matrix counts. Changes nothing."""
import importlib.util, json, sys
p = "dev/audit/rounds/round13/D8/s3-twin/d8_s3_matrix.py"
s = importlib.util.spec_from_file_location("m", p)
m = importlib.util.module_from_spec(s); sys.modules["m"] = m; s.loader.exec_module(m)
seen = {}
class L(list):
    pass
r = m._run_matrix(None)
for k, v in r["violations"].items():
    if k in ("dhw_ungated_when_no_dhw", "opt_in_live_but_disabled"):
        print("ITEMS", k, json.dumps(v))
print("ITEMS-DONE")
