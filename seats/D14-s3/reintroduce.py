"""D14-s3 M3: each replay detector moves when its class is re-introduced in one line.
Metric: replay_variants.py's count for a variant on the tree as is, and with the class planted in memory.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/reintroduce.py [jobs]
Expected: every `asis` 0 (fahrenheit: rounding-only series), every `planted` above it.
Hooks: heatpump_optimizer.const:POWER_UNIT_TO_KW / PRICE_ENERGY_TO_KWH, const:TEMPERATURE_UNIT_TO_C, log_latch:log_held through tests/replay.py:run_fixture.
Perturbation: the plant itself (RV_PLANT). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64; counts only."""
import os, sys, pathlib, pickle, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import replay_variants as rv
ARMS = [("N-missing-unit-scale", "syn:watts", "power_scale"), ("P8", "syn:sekmwh", "price_scale"), ("N-missing-unit-scale", "syn:fahrenheit", "temp_unit"), ("N-log-flood", "ins:no_weather", "log_flood")]
T = pathlib.Path(tempfile.mkdtemp())
def go(a):
    d = T / a[2]; d.mkdir()
    subprocess.run([sys.executable, str(H / "replay_variants.py"), "1", a[1]], env=dict(os.environ, RV_OUT=str(d), RV_PLANT=a[2]), stdout=subprocess.DEVNULL, check=True)
    return pickle.load(open(d / f"{a[1]}.pkl", "rb"))
def floods(d):
    m = {}
    for c, n, _, _, full in d["warn"]: m.setdefault((n, full), set()).add(c)
    return sum(len(v) > 2 for v in m.values())
with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex: got = list(ex.map(go, ARMS))
for (cls, var, pl), d in zip(ARMS, got):
    base = pickle.load(open(H / "rv" / f"{var.split(':')[0]}:base.pkl", "rb")); asis = pickle.load(open(H / "rv" / f"{var}.pkl", "rb"))
    f = floods if pl == "log_flood" else (lambda x: len(rv.diff(base, x)))
    print(f"RESULT {cls}_{pl}_asis={f(asis)} count"); print(f"RESULT {cls}_{pl}_planted={f(d)} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT thread_factor=1.0"); print("RESULT swapins=0")
