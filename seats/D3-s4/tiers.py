"""Run every mutant through forkdrive.py in tiers, cheap sections first; a killed mutant leaves the queue.

metric: per mutant, killed at tier N or alive after every (script, section) that reaches it
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/tiers.py   (needs ~/s4work/{inv.json,plans.bin,reach/})
tiers: tw0-tw1 the twins of twins.py; tm0-tm2 the module-level mutants, rebound in the fork; t0 recorded killer <=5 s; t05 recorded killer >5 s; t1 every script <=1 s; t2 every script 1-5 s; t3 every script 5-30 s; t13 is t1-t3 in one pass; tkf/tmkf the recorded killer, statement-level; tf/twf/tmf every script, every section, statement-level reach (what closes the universe); t4 every script >30 s
expected: RESULT lines per tier; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import collections, glob, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
W = os.path.expanduser("~/s4work/"); HERE = os.path.dirname(os.path.abspath(__file__)); PKG = "custom_components/heatpump_optimizer/"
inv = json.load(open(W + "inv.json"))
R = {os.path.basename(f)[:-5]: json.load(open(f))["spans"] for f in glob.glob(W + "reach/*.json")}
FINE = {os.path.basename(f)[:-5]: json.load(open(f))["spans"] for f in glob.glob(W + "rf/*.json")}
only = [a for a in sys.argv[1:] if a.startswith("t")]
def rows(): return [json.loads(l) for f in glob.glob(W + "t*/*.jsonl") for l in open(f) if l.endswith("\n")]
def tier(name, lo, hi, killer_only):
    if name.startswith("tm"): os.environ["REBIND"] = "1"
    d = W + name + "/"; os.makedirs(d, exist_ok=True); dead = {r["key"] for r in rows() if r["res"] in ("killed", "same-bytecode", *(() if name.startswith("tm") else ("noswap",)))}
    alive = [s for s in inv if s["key"] not in dead and bool(s.get("twin")) == name.startswith("tw")]; jobs = []
    if name.startswith("tm"): ns = {r["key"] for r in rows() if r["res"] == "noswap"}; alive = [s for s in alive if s["key"] in ns]
    fine = name.endswith("f"); skip = ("doc_claims", "structure", "typing_ruler", "class_ratchet") if fine else ()
    for n, sp in ({**R, **FINE} if fine else R).items():
        if n in skip: continue  # source and process readers: diskdrive.py and typedrive.py run these
        c = sum(x["s"] for x in sp)
        if killer_only: ks = [s["key"] for s in alive if s["killer"] == f"tests/{n}.py"]
        else: ks = [s["key"] for s in alive]
        if ks and any(lo < x["s"] <= hi for x in sp): open(d + n + ".txt", "w").write("\n".join(ks)); jobs.append((c, n))
    def go(n):
        t = W + "tmp/" + name + "-" + n; os.makedirs(t, exist_ok=True)
        env = {**os.environ, "TMPDIR": t, "HPO_PLANDATA": t + "/plan.json", "MINSPAN": str(lo), "MAXSPAN": str(hi)}; t0 = time.time()
        r = subprocess.run([sys.executable, HERE + "/forkdrive.py", "drive", f"tests/{n}.py", W + (f"rf/{n}.json" if fine and n in FINE else f"reach/{n}.json"), d + n + ".txt", d + n + ".jsonl"], env=env, stderr=open(d + n + ".err", "w"), stdout=subprocess.DEVNULL)
        with open(W + "drive.log", "a") as f: f.write(f"{name} {n} exit={r.returncode} wall={time.time() - t0:.0f}\n")
    with ThreadPoolExecutor(4) as ex: list(ex.map(go, [n for _, n in sorted(jobs)]))
    dead = {r["key"] for r in rows() if r["res"] in ("killed", "same-bytecode", "noswap")}
    with open(W + "drive.log", "a") as f: f.write(f"TIER {name} alive {sum(s['key'] not in dead for s in inv if bool(s.get('twin')) == name.startswith('tw'))} {collections.Counter(r['res'] for r in rows())} done\n")
TIERS = {t[0]: t for t in (("t0", -1, 5, True), ("t05", 5, 1e9, True), ("t1", -1, 1, False), ("t2", 1, 5, False), ("t3", 5, 30, False), ("t13", -1, 30, False), ("t4", 30, 1e9, False), ("tkf", -1, 1e9, True), ("tmkf", -1, 1e9, True), ("tf", -1, 1e9, False), ("twf", -1, 1e9, False), ("tmf", -1, 1e9, False), ("tm0", -1, 5, True), ("tm1", 5, 1e9, True), ("tm2", -1, 5, False), ("tw0", -1, 5, False), ("tw1", 5, 1e9, False))}
for t in ([TIERS[n] for n in only] if only else TIERS.values()):
    if (not only and t[0] not in ("t13", "tkf", "tmkf", "tf", "twf", "tmf", "tm0", "tm1", "tm2", "tw0", "tw1")) or t[0] in only: tier(*t)
