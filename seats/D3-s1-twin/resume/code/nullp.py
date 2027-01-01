"""Runs one script with the switches of the given sites compiled in and every switch off, no fork.

usage (from a worker tree): nullp.py SCRIPT IDS.json [lo hi]   prints whether the script survives it."""
import builtins, io, json, os, sys, traceback

sys.path.insert(0, "@ROOT@/bin")
import d3_runner as R

script, ids = sys.argv[1], json.load(open(sys.argv[2]))
if len(sys.argv) > 3:
    ids = ids[int(sys.argv[3]):int(sys.argv[4])]
S = R.sites("@ROOT@/work")
idx = {s["id"]: n for n, s in enumerate(S)}
nums = {idx[i]: S[idx[i]] for i in ids}
builtins.d3sw = lambda n: False
bad = R.install(nums)
codes, g = R.prepare_script(script)
real = sys.stdout
sys.stdout = R.Out()
null = os.open(os.devnull, os.O_WRONLY)
os.dup2(null, 2)
res = "ran to the end"
try:
    for u, c in enumerate(codes):
        exec(c, g)
except SystemExit as e:
    res = "exit %s" % e.code
except BaseException as e:
    res = "unit %d: %r | %s" % (u, e, traceback.format_exc().strip().splitlines()[-4:])
out = "".join(sys.stdout.parts)
sys.stdout = real
fails = [l for l in out.splitlines() if R.NAME.match(l)]
print("RESULT", len(nums), "switches,", len(bad), "not compilable:", res, "| fail lines", len(fails), fails[:3], flush=True)
os._exit(0)
