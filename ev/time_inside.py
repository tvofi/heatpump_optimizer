"""The processor time of one winter/tariff+cycle solve spent in the batched top-k: python ec10.py <tag>, in either tree."""
import sys
import time
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from heatpump_optimizer import tariff as T
from stress import build_case, sweep_combinations
real = T._smooth_topk_sum_batch
box = [0.0, 0, 0]
def timed(v, k, tau):
    t = time.thread_time()
    out = real(v, k, tau)
    box[0] += time.thread_time() - t; box[1] += 1; box[2] += len(v)
    return out
T._smooth_topk_sum_batch = timed
c = dict(next(c for c in sweep_combinations() if c["label"] == "winter/tariff+cycle"))
c.pop("label")
for _ in range(2):
    box[:] = [0.0, 0, 0]
    t = time.thread_time(); build_case(**c); t = time.thread_time() - t
    print(f"{sys.argv[1]}: solve {t:.2f} s, in the batched top-k {box[0]:.2f} s over {box[1]} charges, {box[2]} rows", flush=True)
