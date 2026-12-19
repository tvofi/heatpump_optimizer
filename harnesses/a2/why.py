import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round12pre/D16/k2"))
import m4_effect as m
from heatpump_optimizer import pump_arbiter as pa
m.Pump.KI = float(sys.argv[1]); m.Pump.CV = "supply"; m.Pump.STOP_MARGIN=float(sys.argv[2])
os_ = pa._note_stop
def ns(held, rec, inlet, base):
    print("note_stop sent_c", rec.sent_c, "base", round(base,2), "inlet", inlet, "stop_gap before", held.stop_gap_k)
    return os_(held, rec, inlet, base)
pa._note_stop = ns
_sub = m.Pump._sub
def sub(self, dt):
    was = self.run; s = self.s; sup = self.supply()
    _sub(self, dt)
    if was and not self.run: print(f"  pump stop: s={s:.2f} supply={sup:.2f} sp={self.sp} reason={'margin' if sup > self.sp + self.STOP_MARGIN else 'floor'}")
    if not was and self.run: print(f"  pump start: supply={sup:.2f} sp={self.sp}")
m.Pump._sub = sub
space = [0.0, 0.0] + [2.5] * 8
plan, pump, _ = m.run(space, [0.0]*len(space), water=28.0)
print("starts", pump.starts)
