"""D14-s1: N-unordered-tiebreak. The published coordinator payload under several PYTHONHASHSEEDs.
Metric: differing = topologies whose captured payload is not identical across the seeds (order kept, floats exact).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/hash_ties.py [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: differing=0; --perturb: >0 (exact).
Hooked: tests/golden.py:_capture_coordinator -> coordinator._build_data_dict. Perturbation (in memory): the
published "reasons"-like payload gains one list built by iterating a set of strings.
Machine: box B7. Counts only.
"""
import hdr, sys, os, json, hashlib, subprocess, concurrent.futures as cf
if "--one" in sys.argv:
    import golden
    name = sys.argv[sys.argv.index("--one")+1]
    cap = golden._capture_coordinator(golden.coordinator_scenarios()[name])
    if "--perturb" in sys.argv: cap = {"c": cap, "tie": list({"space","dhw","off","solar","wood"})}
    print("HASH", hashlib.sha256(json.dumps(cap, default=str).encode()).hexdigest()); sys.exit()
import golden
names = list(golden.coordinator_scenarios()); seeds = ("0","1","2","3")
def one(a):
    n, s = a
    p = subprocess.run([sys.executable, __file__, "--one", n] + [x for x in sys.argv[1:] if x=="--perturb"], env={**os.environ,"PYTHONHASHSEED":s}, capture_output=True, text=True)
    h = [l.split()[1] for l in p.stdout.splitlines() if l.startswith("HASH")]
    if not h: print("ERR", n, s, p.stderr[-400:])
    return n, s, h[0] if h else "ERR"+s
with cf.ThreadPoolExecutor(3) as ex: res = list(ex.map(one, [(n,s) for n in names for s in seeds]))
bad = 0
for n in names:
    hs = {h for m,_,h in res if m==n}; bad += len(hs)>1; print(f"SEAM {n} distinct={len(hs)}")
print(f"RESULT topologies={len(names)} cells"); print(f"RESULT differing={bad} cells"); hdr.tail()
