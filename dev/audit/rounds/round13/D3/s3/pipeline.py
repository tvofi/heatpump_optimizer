#!/usr/bin/env python3
"""Stage the fork drives over every script: the ledger's killer first, then every other script that reaches the line.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/pipeline.py <work dir> <slots>   (resumable)
Needs <work>/mutants.json and <work>/cov/<script>.json (forkmut.py record); appends <work>/fork/<script>.<pass>.jsonl"""
import concurrent.futures as cf, glob, json, os, subprocess, sys, time
W, SLOTS = os.path.abspath(sys.argv[1]), int(sys.argv[2])
PKG = "custom_components/heatpump_optimizer/"
M = {m["id"]: m for m in json.load(open(f"{W}/mutants.json"))}
os.makedirs(f"{W}/fork", exist_ok=True)
NAMES = "assistant open_meteo features_cycle boost_duration block_duty manual_plan features_dhw features_plan features_inputs features_actuation features_model features_surface debug_collect guard_pins config_flow_steps finite_boundary features setup_check validate plan_view frontend solar_alignment wood_advisor entities".split()
def killed():
    return {json.loads(l)["id"] for f in glob.glob(f"{W}/fork/*.jsonl") + glob.glob(f"{W}/real/*.jsonl") for l in open(f) if '"KILLED"' in l}
def cov(s):
    try:
        c = json.load(open(f"{W}/cov/{s}.json"))
    except (OSError, ValueError):
        return None
    return c if c["rc"] in (0, None) or 0 < c["fails"] < 10 else {"cover": {}, "secs": []}
def one(s, pas):
    t0 = time.time()
    while not (c := cov(s)):
        if os.path.exists(f"{W}/recall.done") or time.time() - t0 > 5400:
            print(f"{s} pass{pas}: no recording", flush=True); return
        time.sleep(5)
    done, take = killed(), []
    for m in M.values():
        if m["id"] in done or not (m["fn"] or m["kind"] == "CONST"): continue
        if pas == 2 and m["triage"] and m["triage"]["verdict"] == "equivalent": continue  # driven by its reaching scripts in the group runs
        reach = c["cover"].get(m["file"][len(PKG):], {}).get(str(m["probe"]))
        if (reach or not m["fn"]) and (pas == 2 or m["killer"] == f"tests/{s}.py"): take.append(m)
    if not take: return
    json.dump(take, open(f"{W}/fork/{s}.{pas}.in.json", "w"))
    r = subprocess.run([sys.executable, "dev/audit/rounds/round13/D3/s3/forkmut.py", "drive", f"tests/{s}.py", f"{W}/cov/{s}.json",
                        f"{W}/fork/{s}.{pas}.in.json", f"{W}/fork/{s}.{pas}.jsonl", "--jobs", "2", "--units", "12" if pas == 1 else "24", "--maxsec", "120" if pas == 1 else "20"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    print(f"{s} pass{pas} {time.time()-t0:.0f}s", next((l for l in r.stderr.splitlines()[::-1] if l.startswith("RESULT")), r.stderr[-300:]), flush=True)
if len(sys.argv) > 3:  # pass 2 alone, most informative scripts first
    NAMES = sys.argv[3].split(",")
for pas in ((2,) if len(sys.argv) > 3 else (1, 2)):
    with cf.ThreadPoolExecutor(SLOTS) as ex:
        for f in [ex.submit(one, s, pas) for s in NAMES]: f.result()
print("PIPELINE DONE", len(killed()), "killed", flush=True)
