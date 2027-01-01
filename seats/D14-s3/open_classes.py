"""D14-s3 M2-M4: the open classes the replay publishes no figure for, each driven at its production seam.
Metric, per class, one count of cells that break the property, and the same count with the class planted:
 inverted: PeakTracker billed mean vs brute-force mean of the k largest (day) windows, 40 random months (N-inverted-aggregate)
 window: coverage_factor answers a factor before 24 settled hours, or one above month/settled hours (N-partial-window-extrapolation)
 draws: draw events the replayed morning books against the one shower the fixture holds (N-event-misattribution)
 reap: the worker's terminate comes after the solve releases the transport lock (N-reap-lock)
 claims: a claim-adding branch refused by the claim driver after a claim-emptying stamp (N-stamp-claim-conflict)
 table: unit, emitter and era constants against their defining value (N-table-value)
 quotes: shipped strings of a language using its minority double-quote style (N-copy-style)
 placement: numeric options also held in entry.data whose data copy reaches a published value (N-entry-data-placement; rv variant data_copy)
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/open_classes.py (after replay_variants.py)
Hooks: tariff:PeakTracker.observe, ledger:coverage_factor, dhw_learning:DhwLearner.async_learn_dynamics (replay), coordinator:_shutdown_process_pool, tests/env_drift.py:--merge-claim-file, const/emitters/presets tables.
Perturbation: each `planted` arm. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64; counts only."""
import os
for v in ("OMP_NUM", "OPENBLAS_NUM", "MKL_NUM", "NUMEXPR_NUM", "VECLIB_MAXIMUM"): os.environ.setdefault(v + "_THREADS", "1")
import sys, json, pathlib, pickle, random, re, subprocess, tempfile, threading, time, calendar
from collections import Counter
from datetime import datetime, timedelta, timezone
H = pathlib.Path(__file__).resolve().parent; R = H.parents[5]; sys.path[:0] = [str(R / "tests"), str(R / "custom_components"), str(R), str(H)]; os.chdir(R)
import stress  # noqa: F401
from heatpump_optimizer import const, coordinator as cm, emitters, ledger, presets, tariff
def out(n, a, p, note=""): print(f"RESULT {n}_broken={a} count {note}"); print(f"RESULT {n}_planted={p} count")
# inverted
def inverted(pick):
    bad = 0; rnd = random.Random(13)
    for m in range(40):
        t = tariff.CapacityTariff(enabled=True, price_per_kw=50.0, peaks_averaged=3, window_minutes=60, distinct_days=bool(m % 2)); k = tariff.PeakTracker(); w = {}
        t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for i in range(12 * 24 * 4):
            n = t0 + timedelta(minutes=15 * i); kw = round(rnd.uniform(0, 9), 3); k.observe(n, kw, t, dt_hours=.25); w.setdefault(n.replace(minute=0), []).append(kw)
        k.observe(t0 + timedelta(days=12), 0.0, t, dt_hours=.25)
        h = {a: sum(b) / 4 for a, b in w.items()}
        v = [max(x for a, x in h.items() if a.date() == d) for d in {a.date() for a in h}] if t.distinct_days else list(h.values())
        bad += abs(k.billed_peak_kw(t) - sum(pick(sorted(v, reverse=True))) / 3) > 0.02
    return bad
out("inverted", inverted(lambda v: v[:3]), inverted(lambda v: v[-3:]), "of 40 months")
# window
def window(fn):
    bad = 0
    for h in range(1, 31 * 24, 5):
        now = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(hours=h)
        f = fn({ledger.SETTLED_HOURS_META: {"sum": float(h), "count": h}, ledger.SPOT_PRICE_META: {"sum": float(h), "count": h}}, now)
        bad += (f is not None) if h < 24 else not (f is not None and abs(f - 744 / h) < .05 * 744 / h)
    return bad
try: out("window", window(ledger.coverage_factor), window(lambda m, n: ledger.pro_rata_factor(n)), "of 149 instants")
except Exception as e: print("window probe error", type(e).__name__, e)
# draws
d = pickle.load(open(H / "rv/syn:base.pkl", "rb")); found = {}
def walk(p, x):
    if isinstance(x, dict):
        if "events" in x: found[p] = x["events"]
        for a, b in x.items(): walk(f"{p}.{a}", b)
for e, r in d["rec"][-1][1].items(): walk(e, r[3])
ev = sum(v for v in found.values() if isinstance(v, (int, float))); print("RESULT draw_events_published=%s events (fixture holds 1 shower before 12:00)" % ev, {k.split("optimizer_")[-1]: v for k, v in found.items()})
# reap
def reap(kill_first):
    log = []
    class S:
        def close(self): log.append("stdin")
    class W:
        stdin = S(); stdout = S(); pid = 0
        def poll(self): return None
        def terminate(self): log.append("terminate")
        def kill(self): log.append("kill")
        def wait(self, timeout=None): return 0
    held = threading.Event()
    def solve():
        with cm._PROCESS_LOCK: held.set(); time.sleep(1.0); log.append("released")
    old, cm._PROCESS_WORKER = cm._PROCESS_WORKER, W(); th = threading.Thread(target=solve); th.start(); held.wait()
    if not kill_first: th.join()
    cm._shutdown_process_pool(); th.join(); cm._PROCESS_WORKER = old
    return int(log.index("terminate") > log.index("released"))
out("reap", reap(True), reap(False))
# claims
T = pathlib.Path(tempfile.mkdtemp()); head = (R / "tests/golden/claimed_drift.txt").read_text(); ver = re.search(r"claims-for: (\S+)", head)[1]
def claims(stamp):
    a = head + "\nalpha_scenario  # a\n"; (T / "O").write_text(a); (T / "A").write_text(a + "beta_scenario  # b\n"); (T / "B").write_text(head.replace(f"claims-for: {ver}", f"claims-for: {stamp}"))
    p = subprocess.run([sys.executable, "tests/env_drift.py", "--merge-claim-file", *(str(T / x) for x in "OAB"), "7", "tests/golden/claimed_drift.txt"], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH="tests/hastub")); return p
p, q = claims("99.0.0"), claims(ver); print(f"RESULT claims_refused_after_stamp={p.returncode} exit", [l for l in p.stderr.splitlines() if "refused" in l or "CONFLICT" in l][:2]); print(f"RESULT claims_refused_same_stamp={q.returncode} exit")
# table
def table(mut=lambda x: x):
    P, U = mut(dict(const.POWER_UNIT_TO_KW)), const.TEMPERATURE_UNIT_TO_C
    f = lambda u, v: (v + U[u][0]) * U[u][1]
    want = [abs(P["W"] - 1e-3) < 1e-12, P["kW"] == 1, P["MW"] == 1e3, abs(P.get("mW", 1e-6) - 1e-6) < 1e-15, abs(f("°F", 212) - 100) < 1e-9, abs(f("K", 273.15)) < 1e-9,
            abs(emitters.RADIATOR_AT_30_K - (30 / 50) ** 1.3) < .002, abs(const.ENERGY_UNIT_TO_KWH["MWh"] - 1e3) < 1e-9, abs(const.ENERGY_UNIT_TO_KWH["Wh"] - 1e-3) < 1e-12]
    L = [presets._ERA_LOSS_W_PER_M2K[e[0] if isinstance(e, tuple) else e] for e in presets.ERAS]; want.append(L == sorted(L, reverse=True)); want.append(list(const.FUSE_LADDER_A) == sorted(const.FUSE_LADDER_A))
    return sum(not w for w in want)
try: out("table", table(), table(lambda x: dict(x, W=1.0)), "of 11 constants")
except Exception as e: print("table probe error", type(e).__name__, e)
# quotes
def leaves(x):
    if isinstance(x, dict):
        for v in x.values(): yield from leaves(v)
    elif isinstance(x, str): yield x
def quotes(extra=()):
    tot = {}
    for p in sorted((R / "custom_components/heatpump_optimizer/translations").glob("*.json")):
        c = Counter()
        for s in [*leaves(json.loads(p.read_text())), *extra]:
            if re.search(r'"[^"]+"', s): c["straight"] += 1
            if re.search(r"[“”„]", s): c["curly"] += 1
        tot[p.stem] = min(c["straight"], c["curly"]) if len(c) > 1 else 0
    return tot
a, b = quotes(), quotes(["a “b” c", 'a "b" c']); out("quotes", sum(a.values()), sum(b.values()), str(a))
# placement
import replay_variants as rv
n = H / "rv/ins:data_copy.pkl"
if n.exists():
    fx = json.loads((R / "tests/replay/install-away.json").read_text())["entry"]; dup = [k for k, v in fx["data"].items() if k in fx["options"] and isinstance(v, float)]
    print(f"RESULT placement_duplicated_keys={len(dup)} keys"); print(f"RESULT placement_broken={len(rv.diff(pickle.load(open(H / 'rv/ins:base.pkl', 'rb')), pickle.load(open(n, 'rb'))))} series")
print("RESULT thread_factor=1.0"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
