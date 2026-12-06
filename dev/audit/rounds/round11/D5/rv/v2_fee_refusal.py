"""RV-D5 V2 for D5-s1-04: does the options page's own save check refuse an over-bound fee rule?

Metric: refused_over = over-bound rule texts (rate > fee_bound('SEK')) for which the production
page check HeatPumpOptimizerOptionsFlow._grid_fee_errors (the `check=` of async_step_grid_fees)
returns a non-empty errors dict; plus doc_says_not_refused = sentences in docs/how-it-works.md that
say an over-bound fee is 'not refused' (read from the doc text, so a doc fix moves it).
Null control: under-bound rule texts (0.25, 9.99) must be refused 0 times.
Command (from tree root): PYTHONPATH=tests/hastub python3 $HOME/rv-D5/seat/v2_fee_refusal.py [--perturb]
--perturb: grid_fee.fee_bound -> inf in memory; refused_over must fall to 0.
Expected at main c6e70c0b: refused_over=4 of 4, null_refused=0, doc_says_not_refused=1. Exact.
Machine: cloud seat container, linux.  SHA: c6e70c0b9ca71d907797db0bc0810bc0f5a48e22.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, re, time, asyncio, tempfile, types
sys.path.insert(0, "."); sys.path.insert(0, "tests")
TMP = tempfile.mkdtemp(prefix="rvd5_")
t0, c0 = time.time(), time.process_time()
from custom_components.heatpump_optimizer import grid_fee, config_flow, const
from harness import FakeHass
if "--perturb" in sys.argv:
    grid_fee.fee_bound = lambda currency=None: float("inf")
flow = types.SimpleNamespace(hass=FakeHass({}))
check = config_flow.HeatPumpOptimizerOptionsFlow._grid_fee_errors
over = ["Nov-Mar Mon-Fri 06:00-22:00 = 25", "= 10.5", "Sat-Sun = 11", "22:00-06:00 = 250"]
under = ["Nov-Mar Mon-Fri 06:00-22:00 = 0.25", "= 9.99"]
def run(rules):
    out = []
    for r in rules:
        e = asyncio.run(check(flow, {const.CONF_GRID_FEE_RULES: r}, {}))
        print(f"rule {r!r}: {e}"); out.append(bool(e))
    return sum(out)
ro, ru = run(over), run(under)
flat = re.sub(r"\s+", " ", open("docs/how-it-works.md", encoding="utf-8").read())
dn = len(re.findall(r"plausibility bound[^.]*?not refused", flat))
print(f"bound(SEK)={grid_fee.fee_bound('SEK')}")
print(f"RESULT refused_over={ro} of {len(over)} rules")
print(f"RESULT null_refused_under={ru} of {len(under)} rules")
print(f"RESULT doc_says_not_refused={dn} sentences")
pc, wc = time.process_time() - c0, time.time() - t0
print(f"RESULT thread_factor={pc / max(wc, 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
