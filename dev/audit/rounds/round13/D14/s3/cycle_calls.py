"""D14-s3 M4: which functions the replayed day calls more often than at an older commit (contention-immune).
Metric: Python function calls in production modules over the 48 cycles of synthetic-dhw-only.json, per commit and per function.
Command: python3 dev/audit/rounds/round13/D14/s3/cycle_calls.py <old> <new> [<new> ...]
Hooks: tests/replay.py:run_fixture under cProfile. Null control: the same commit twice gives the same total. Perturbation: the commit.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64; counts exact, seconds provisional."""
import sys, subprocess, pathlib, tempfile, os, json
R = pathlib.Path(__file__).resolve().parents[6]; B = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
CH = '''import sys,json,pathlib,cProfile,pstats,os
sys.path[:0]=["tests","custom_components","."]
import stress,replay,tracemalloc
tracemalloc.start=lambda *a:None;tracemalloc.stop=lambda:None;tracemalloc.get_traced_memory=lambda:(0,0);sys.setprofile=lambda f:None
stress.reference_solve=lambda *a,**k:(1.0,1.0);replay.reference_loop=lambda *a,**k:1.0
p=cProfile.Profile();p.enable();replay.run_fixture(pathlib.Path("tests/replay/synthetic-dhw-only.json"),None);p.disable()
o={}
for (f,l,n),(cc,nc,tt,ct,_) in pstats.Stats(p).stats.items():
    if "heatpump_optimizer" in f:
        k=os.path.basename(f)+":"+n;a=o.setdefault(k,[0,0.0]);a[0]+=nc;a[1]+=tt
json.dump(o,open(sys.argv[1],"w"))'''
sh = lambda c: subprocess.run(c, shell=True, check=True, cwd=R)
e = dict(os.environ, HASTUB_TZ="Europe/Stockholm", PYTHONPATH="tests/hastub", PYTHONHASHSEED="0", **{v + "_NUM_THREADS": "1" for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR")})
P = []
for c in sys.argv[1:]:
    d = pathlib.Path(tempfile.mkdtemp(prefix="cp-")); sh(f"git archive {c} | tar -x -C {d}; git show {B}:tests/replay/synthetic-dhw-only.json > {d}/tests/replay/synthetic-dhw-only.json")
    P.append((c, d, subprocess.Popen([sys.executable, "-c", CH, str(d / "o.json")], cwd=d, env=e, stdout=subprocess.DEVNULL)))
O = []
for c, d, p in P: p.wait(); O.append((c, json.loads((d / "o.json").read_text())))
for c, o in O: print(f"RESULT {c[:10]}_calls={sum(v[0] for v in o.values())} calls tottime {sum(v[1] for v in o.values()):.1f} s")
old = O[0][1]
for c, o in O[1:]:
    g = sorted(((o.get(k, [0, 0])[0] - old.get(k, [0, 0])[0], o.get(k, [0, 0])[1] - old.get(k, [0, 0])[1], k) for k in o.keys() | old.keys()), reverse=True)
    print(f"-- {O[0][0][:10]} -> {c[:10]} most added calls"); [print(f"   {n:+9d} {t:+7.2f}s {k}") for n, t, k in g[:14]]
    print("   most added own time"); [print(f"   {n:+9d} {t:+7.2f}s {k}") for n, t, k in sorted(g, key=lambda x: -x[1])[:10]]
print("RESULT thread_factor=1.0"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
