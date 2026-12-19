# a2: trace the stop-gap bound vs written target on supply-controlled pump, Ki 0.04.
import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round12pre/D16/k2"))
import m4_effect as m
from heatpump_optimizer import pump_arbiter as pa
m.Pump.KI = float(sys.argv[1]); m.Pump.CV = "supply"
orig_b, orig_s = pa._feedback_bounds, pa._note_stop
trace = []
def fb(held, rec, inp, inlet):
    lo, hi = orig_b(held, rec, inp, inlet)
    sb = None if held.stop_gap_k is None else inlet - held.stop_gap_k + pa.FEEDBACK_STOP_MARGIN_K
    trace.append(("bounds", round(inlet,2), round(lo,2), None if sb is None else round(sb,2)))
    return lo, hi
def ns(held, rec, inlet, base):
    trace.append(("stop", round(inlet,2), rec.sent_c, round(base,2)))
    return orig_s(held, rec, inlet, base)
pa._feedback_bounds, pa._note_stop = fb, ns
space = [0.0, 0.0] + [2.5] * 8
plan, pump, _ = m.run(space, [0.0]*len(space), water=28.0)
for r in pump.log[30:150]:
    pass
stops = [t for t in trace if t[0] == "stop"]
print("stops noted:", stops)
bt = [t for t in trace if t[0] == "bounds" and t[3] is not None]
print("bounds after stop memory (inlet, lo, stopbound) first/last:", bt[:3], bt[-3:])
sps = [r[3] for r in pump.log if r[0] >= 30]
print("min written sp after step2:", min(sps), "starts", pump.starts)
# how many writes sit above the stop bound
print("passes where stopbound binds (stopbound >= lo-1e-9):", sum(1 for t in bt if t[3] >= t[2]-1e-9), "of", len(bt))
