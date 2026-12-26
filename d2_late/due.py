"""due.py TREE TAG: rows 413, 301, 53 and 165 with a disinfection due in 28 h, in 12 h and overdue: electricity, what the tap misses, the hottest store, steps held at it."""
import dataclasses, json, os, sys
J = os.path.dirname(os.path.abspath(__file__))
tree, tag = os.path.abspath(sys.argv[1]), sys.argv[2]
sys.argv = ["solve.py", "run", tree, "x", "x"]
src = open(J + "/solve.py").read()
exec(src[:src.index('\nif what == "rows":')].replace("os.path.dirname(os.path.abspath(__file__))", repr(J)))
warnings.simplefilter("ignore")
R = json.load(open(J + "/rows.json"))
for i in (413, 301, 53, 165):
    kind, name, w = R[i]
    for left in (28.0, 12.0, -1.0):
        given = problem("install", w)
        params = dataclasses.replace(given[0], dhw_combi_legionella_force=True)
        state = given[2]
        state.dhw_hours_since_legionella = float(params.dhw_legionella_interval_days) * 24.0 - left
        for v in range(int(os.environ.get("VARIANTS", "2"))):
            d = solve("install", None, v, given=(params, *given[1:]))
            tank, need = np.array(d["dhw"])[1:], np.array(d["need"])
            m = min(len(tank), len(need))
            tap = np.minimum(need[:m], params.dhw_everyday_max_c if hasattr(params, "dhw_everyday_max_c") else params.dhw_max_temp)
            top = float(tank.max())
            print(json.dumps({"tree": tag, "row": i, "due in": left, "v": v, "kwh": round(float((np.array(d["space"]) + np.array(d["hot"])).sum()) / 4, 1), "hot kwh": round(float(np.array(d["hot"]).sum()) / 4, 1),
                              "bill": d["bill"], "tap missed": round(float(np.maximum(tap - tank[:m], 0).sum()) / 4, 2), "top": round(top, 1), "steps within 1 K of it": int((tank > top - 1.0).sum()),
                              "at 59.5": int((tank >= 59.5).sum()), "cycle step": int(np.argmax(need)), "cpu": d["cpu"], "status": d["status"][:12]}), flush=True)
