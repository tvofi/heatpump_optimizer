"""A mode entity that leaves its duty and returns between two reads, at interval <30*step>, for a pattern of reads (1 = flapped). House folds over 120 cycles."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from datetime import timedelta
for step in (1, 4):
  for pat in ("0", "1", "01", "011", "0111", "011111", "01111111"):
    r = M.Rig(optimization_interval=30.0 * step); put = r.put; c = [0]
    def p(t, put=put, r=r, c=c):
        put(t); s = r.co.hass.states.get("select.mode"); s.last_changed = t - timedelta(minutes=5) if pat[c[0] % len(pat)] == "1" else M.START - timedelta(days=2)
    r.put = p
    for i in range(120):
        c[0] = i; r.cycle()
        for j in range(step): r.interval(r.hold())
    print(f"FLAP {30 * step} min pattern {pat:9s} house folds {r.co._learned.house_heat_loss_samples} of 120")
