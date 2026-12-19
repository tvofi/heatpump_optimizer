# a2: perturbation in the fix direction: the stop memory bounds later targets at (stopping target + margin), absolute.
import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round12pre/D16/k2"))
import m4_effect as m
from heatpump_optimizer import pump_arbiter as pa
m.Pump.KI = float(sys.argv[1]); m.Pump.CV = "supply"; m.Pump.STOP_MARGIN=float(sys.argv[3]); m.ENTITY_STEP[0]=float(sys.argv[4])
STOP = {}
if sys.argv[2] == "fix":
    ob, os_ = pa._feedback_bounds, pa._note_stop
    def ns(held, rec, inlet, base):
        if rec.sent_c is not None and rec.sent_c < base:
            STOP[id(held)] = max(STOP.get(id(held), -1e9), rec.sent_c)
        return os_(held, rec, inlet, base)
    def fb(held, rec, inp, inlet):
        lo, hi = ob(held, rec, inp, inlet)
        if id(held) in STOP:
            lo = max(lo, min(STOP[id(held)] + pa.FEEDBACK_STOP_MARGIN_K, hi))
        return lo, hi
    pa._note_stop, pa._feedback_bounds = ns, fb
space = [0.0, 0.0] + [2.5] * 8
plan, pump, _ = m.run(space, [0.0]*len(space), water=28.0)
mean = sum(m.step_means(pump, k, 1) for k in range(3, 10)) / 7
print(f"RESULT own_starts={pump.starts} mean_kw_3_9={mean:.3f}")
