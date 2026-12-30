"""cold.py <label> <first> <last> <cap>...: the cold two-zone house (-10.0, 19.5, home) per pump size: first step free against forced off, and the check's figures."""
import json, os, sys
sys.argv = [sys.argv[0], sys.argv[1], '{"houses":[],"draws":0}', *sys.argv[2:]]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m.py")).read())
for cap in map(float, sys.argv[5:]):
    for d in range(int(sys.argv[3]), int(sys.argv[4]) + 1):
        eps = np.random.default_rng(1000 + d).uniform(-1, 1, 97) if d else np.zeros(97)
        J = {}
        for how in ("free", "off"):
            FORCE.update(how=how)
            o, r = _why_solve(_WHY_DEAR * (1 + 1e-6 * eps[:96]), -10.0, 19.5 + 0.01 * eps[96], _WHY_HOME, two_zone_enabled=True, max_electrical_power=cap)
            J[how] = r.objective_value
            if how == "free":
                c = o.get_current_action(r, _WHY_T0)["why_now"]["channels"][0]
                e = next((x for x in c.get("drivers", []) if x["code"] == "energy"), None); fl = c.get("floor")
                p0 = r.power_schedule[0]
        print(json.dumps(dict(run=label, kern=kern, cap=cap, draw=d, p0=p0, J=J["free"], off_on=J["off"] - J["free"], energy=e and e["cost"], weight=e and e["weight"], floor=fl,
              holds=bool(e and fl and e["direction"] == "idle" and e["cost"] < -100 and abs(e["weight"]) < 0.5 and fl["with_c"] >= fl["limit_c"]))), flush=True)
