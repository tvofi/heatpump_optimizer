"""Leave-one-out: each file's count with one contributing claim dropped. Writes loo.json."""
import contextlib, importlib.util, io, json, re, sys
from pathlib import Path
RR = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("claims", "dev/audit/rounds/round13/D5/s5/claims.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ALL = list(m.CLAIMS)

def count(claims, f):
    m.CLAIMS[:] = claims
    sys.argv = ["claims.py", "--only", f]
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        m.main()
    return int(re.search(r"^RESULT false_units_total=(\d+)", b.getvalue(), re.M).group(1))

out = {}
for fd in json.load(open(RR / "INPUT.json")):
    f = fd["judge_batch"]["run"].split(" --only ")[1].strip()
    full = count(ALL, f)
    for k, c in enumerate(ALL):
        if c[0] == f:
            n = count(ALL[:k] + ALL[k + 1:], f)
            if n == full - 1:
                out[fd["id"]] = f"{n} with claim {c[1] or c[2][:40]} dropped"
                break
    else:
        out[fd["id"]] = f"no claim whose removal lowers the count {full}"
    print(fd["id"], out[fd["id"]], flush=True)
json.dump(out, open(RR / "loo.json", "w"), indent=1)
