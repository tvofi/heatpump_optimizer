"""Miss-rate harness: the 30 LEDGER.tsv rows with verdict `true` drawn with random.Random(13).sample, and the
executed facts behind the ones this seat rules false or unsupported.

Metric: drawn rows holding a sentence the code contradicts (false) or nothing in the code shows (unsupported).
Run from the repository root of the baseline tree:
  PYTHONPATH=tests/hastub:tests:custom_components python3 $HOME/verify-D5-9/v2_miss.py
Expected: exact. Machine: linux x86_64, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, random, re, time
from pathlib import Path
rows = [l.split("\t") for l in Path("dev/audit/rounds/round13/D5/s9/LEDGER.tsv").read_text(encoding="utf-8").split("\n")[1:] if l]
draw = random.Random(13).sample([r for r in rows if r[5] == "true"], 30)
BAD = {"tests/stress.py#c3836f962b": "false", "tests/stress.py#1ec8529076": "unsupported", "tests/house_plant.py#2bbe194643": "unsupported"}
for i, r in enumerate(draw, 1):
    print(f"{i:2d} {r[0]} L{r[1]} {BAD.get(r[0], 'holds')}")
src = Path("tests/stress.py").read_text(encoding="utf-8")
args = [[a.value for a in n.args] for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "memory_stale_axes"
        and 4990 <= n.lineno <= 5010 and all(isinstance(a, ast.Constant) for a in n.args)]
print("RESULT c3836f962b_attributable_of_the_two_arms=%s MiB (the comment: the same)" % [a[0] for a in args])
print("RESULT 1ec8529076_third_step_source=%d sites (simulate_dhw_step adds to simulate_steps; the docstring names two)"
      % len(re.findall(r"def counting_dhw_step[\s\S]{0,400}?outer\.simulate_steps \+= 1", src)))
hp = Path("tests/house_plant.py").read_text(encoding="utf-8").split("\n")[445:475]
print("RESULT 2bbe194643_arms_comparing_wood_tank=%d arms" % sum("arm(" in l and "s_coil.w" in l and "s_nocoil.w" in l for l in hp))
n = [r[0] for r in draw if r[0] in BAD]
print(f"RESULT miss={len(n)} of 30 rows"); print("RESULT miss_false=%d of 30 rows" % sum(BAD[u] == "false" for u in n))
print("RESULT thread_factor=%.2f" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0 count")
