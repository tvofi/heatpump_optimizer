"""tie.py <label> <first> <last>: the section's other houses that heat in the first step, free against first step forced off, per draw."""
import json, os, sys
a = sys.argv[1:]; sys.argv = [sys.argv[0], a[0], '{"houses":[],"draws":0}']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m.py")).read())


def cut(bounds, *_, **__):
    out = list(real_pins(bounds, *_, **__))
    if FORCE["how"] == "off":
        out[0] = (0.0, 0.0)
    return out


O._apply_pins_to_bounds = cut
HOUSES = {"cold 2.2 kW": (_WHY_DEAR, -10.0, 19.5, _WHY_HOME, dict(two_zone_enabled=True, max_electrical_power=2.2)),
          "too small a pump": (_WHY_DEAR, -15.0, 19.0, _WHY_AWAY, dict(two_zone_enabled=True, max_electrical_power=1.0)),
          "cheap hour": (np.where(np.arange(48) < 4, 0.5, 2.0), -5.0, 21.0, _WHY_HOME, {})}
for d in range(int(a[1]), int(a[2]) + 1):
    eps = np.random.default_rng(1000 + d).uniform(-1, 1, 97) if d else np.zeros(97)
    for name, (pr, od, rm, cfg, kw) in HOUSES.items():
        J, p0 = {}, None
        for how in ("free", "off"):
            FORCE.update(how=how)
            _, r = _why_solve(pr * (1 + 1e-6 * eps[:len(pr)]), od, rm + 0.01 * eps[96], cfg, **kw)
            J[how] = r.objective_value; p0 = r.power_schedule[0] if how == "free" else p0
        print(json.dumps(dict(run=label, kern=kern, house=name, draw=d, p0=p0, J=J["free"], off_on=J["off"] - J["free"])), flush=True)
