"""Part 4's dividing line, on the product's own curve: one outlet sample moves one learner at most. usage: line.py <tree>, PYTHONPATH as rows.py.
A 4-way valve above its set point gives the store less its return's drop (4 K here), and never less than its curve asks for."""
import rows, heatpump_optimizer.thermal_model as tm, heatpump_optimizer.valve_store as vs
from start import first, with_ua
def owner(outlet, tank, rooms, target):
    """'drop', 'shift' or None. rooms: every zone's reading, None where unread."""
    if outlet is None or tank is None or not rooms or any(r is None for r in rooms): return None
    if all(r > target for r in rooms): return "drop"
    if all(r < target for r in rooms): return "shift"
    return None
p0 = rows.base_params(rows.M); p = with_ua(p0, *first(p0)); m = tm.ThermalModel(p); T = 21.
print("measured house at the first value, 4-way valve, outlet 4 K under the store")
for To, tank in ((10., 45.), (5., 55.), (-5., 60.)):
    curve = vs.two_zone_flow_set(p, T, To, m._zone_loss(0., 0.)); outlet = tank - 4
    for name, room in (("over", (21.5, 22.)), ("under", (20.5, 20.)), ("one each side", (21.5, 20.5)), ("at it", (21., 21.)), ("one unread", (21.5, None))):
        o = owner(outlet, tank, room, T); shift = min(25., max(-15., outlet - curve))
        print(f"outdoor {To:3.0f}, store {tank:.0f}, curve {curve:4.1f}: rooms {name:13s} -> {str(o):5s} | shift {shift if o == 'shift' else 0.:+5.1f} K, drop sample {4. if o == 'drop' else 0.:.1f} K | revision 2 gave shift {shift:+5.1f} K")
