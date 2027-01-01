# wrapper: leave-one-out for a claims.py count. Drops the first contradicted row of --file in memory and runs the harness's main again.
import sys, io, json, os, contextlib, importlib.util
s = importlib.util.spec_from_file_location("claims", "dev/audit/rounds/round13/D5/s2/claims.py")
m = importlib.util.module_from_spec(s); sys.path.insert(0, os.path.dirname(s.origin)); s.loader.exec_module(m)
res = {}
for f in sys.argv[1:]:
    mine = [r for r in m.CLAIMS if r[0] == f]; allrows = m.CLAIMS
    def run(rows):
        m.CLAIMS = rows; sys.argv = ["claims.py", "--file", f]; b = io.StringIO()
        with contextlib.redirect_stdout(b): m.main()
        return b.getvalue()
    out = [l for l in run(mine).splitlines() if l.split("\t")[0] in ("CONTRADICTED", "clear", "no-unit")]
    assert len(out) == len(mine)
    i = next(i for i, l in enumerate(out) if l.startswith("CONTRADICTED"))
    o = run(mine[:i] + mine[i+1:]); m.CLAIMS = allrows
    res[f] = int(o.split("RESULT contradicted=")[1].split()[0])
    print(f, res[f], flush=True)
json.dump(res, open(os.path.expanduser("~/work/loo.json"), "w"))
