"""dhw_settle.py <tree>: K of tank fall booked as household draw when nobody drew, after a charge whose dip outlasts the 15 min settle window.
Drives the shipped ChargeSettle.classify/advance and _is_falling; arm `falling` ignores the extension. Truth is 0 K booked for the dip cells.
Null: the same reading with no recovery (a real draw) must book the same K in both arms."""
import sys, datetime as dt, inspect
sys.path[:0] = [sys.argv[1], sys.argv[1] + "/tests/hastub"]
from custom_components.heatpump_optimizer import dhw_learning as D
if len(sys.argv) > 2: D.DHW_CHARGE_SETTLE_HOURS = float(sys.argv[2])
cls = next(c for _, c in inspect.getmembers(D, inspect.isclass) if hasattr(c, "classify") and hasattr(c, "advance"))
def run(cad, tf, tr, depth, back, ext):
    """Heated until 0; falls `depth` K until tf min, back up to -(1-back)*depth at tr min, then standby 0.1 K/h."""
    c = cls(); t0 = dt.datetime(2026, 1, 15, 6, tzinfo=dt.timezone.utc)
    def temp(m):
        if m <= 0: return 50.0
        x = -depth * m / tf if m <= tf else -depth + back * depth * min(1.0, (m - tf) / (tr - tf))
        return 50.0 + x - 0.1 * m / 60
    booked = 0.0; prev = None; heated = True
    for m in range(-60, 181, cad):
        now = t0 + dt.timedelta(minutes=m); T = temp(m); on = m <= 0
        if prev:
            fall = D._is_falling(now, T, prev[1], prev[0], lambda _t: 0.1) if ext else False
            h, s = c.classify(now, on, heated, falling=fall)
            _, due = c.advance(h, s, [prev[1], prev[1] - T, cad / 60, now.hour, False])
            if c.quiet(h, s) and not due and prev[1] - T > 0: booked += max(0.0, prev[1] - T - 0.1 * cad / 60)
            booked += sum(max(0.0, o[1] - 0.1 * o[2]) for o in due)
        prev = (now, T); heated = on
    return booked
print("cadence\tdip_min\trecover_min\tdepth_K\tbooked_with\tbooked_without\tnull_with\tnull_without")
tot = [0.0, 0.0]; ch = n = 0
for cad in (5, 10, 15, 30):
    for tf, tr in ((10, 25), (20, 28), (20, 45), (25, 60)):
        for depth in (1.0, 3.0):
            a, b = run(cad, tf, tr, depth, 1.0, True), run(cad, tf, tr, depth, 1.0, False); x, y = run(cad, tf, tr, depth, 0.0, True), run(cad, tf, tr, depth, 0.0, False)
            n += 1; ch += abs(a - b) > 1e-9; tot[0] += a; tot[1] += b
            print(f"{cad}\t{tf}\t{tr}\t{depth}\t{a:.2f}\t{b:.2f}\t{x:.2f}\t{y:.2f}")
print(f"RESULT cells={n} changed={ch} booked_with={tot[0]:.2f}K booked_without={tot[1]:.2f}K")
