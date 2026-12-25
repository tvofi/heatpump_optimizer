"""python3 proto/breakdown.py ROWS FILES: loop.py's cases of "part1" against "today", by setup. The later file wins for a case given twice."""
import sys, json, collections
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from heatpump_optimizer import thermal_model as TM, optimizer as O, heat_curve
R = {f"{k} {n}": w["config"] for k, n, w in json.load(open(sys.argv[1])) if isinstance(w, dict)}; D = collections.defaultdict(dict)
for f in sys.argv[2:]:
    for d in map(json.loads, open(f)):
        if "error" in d: print("ERROR", d); continue
        D[d["row"], d["tank"], d["four"]][d["rule"]] = d
D = {k: v for k, v in D.items() if len(v) == 2}; T = collections.defaultdict(collections.Counter); rows = collections.defaultdict(set); worse = []
def names(c, p, four, d):
    yield "all"; yield f"{1 + bool(p.two_zone_enabled)} zone(s)"; yield "valve 4-way" if four else "valve 3-way"; yield "climate " + d["climate"]; yield f"start tank {d['tank']:.0f}"
    yield "layout " + str(p.topology_layout); yield "hot water: " + ("coil in the wood tank" if p.dhw_coil_active else "own tank" if p.dhw_enabled else "off")
    yield "fire: " + ("own tank" if p.wood_tank_configured else "into the buffer" if c.get("wood_furnace_enabled") else "none"); yield "valve mode " + str(p.mixing_valve_mode)
    yield "emitters real" if d["real"] else "emitters as planned"; yield "night target" if c.get("comfort_temp_night") not in (None, c.get("comfort_temp_day")) else "one target all day"
    yield "curve: " + (str(c.get("heat_curve_target_kind", "offset")) if heat_curve.commanded(c) else "nothing to write to"); yield "duty " + str(c.get("pump_duty_mode", "not set")); yield "compressor " + str(c.get("compressor_modulation", "not set"))
for k, v in D.items():
    a, b = v["today"], v["part1"]; t = max(0.02, 0.001 * abs(a["number"])); x = b["number"] - a["number"]; w = "worse" if x > t else "better" if x < -t else "same"
    if w == "worse": worse.append((k, a["number"], b["number"]))
    for q in names(R[k[0]], TM.ThermalParameters.from_config(R[k[0]]), k[2], a): T[q][w] += 1; rows[q].add(k[0])
P = [(v["today"], v["part1"]) for v in D.values()]; S = [b for _, b in P if b["still"] > b["idle"] + 1e-9]
print(f"cases {len(P)}, rows {len(rows['all'])}; the new stop acts in {len(S)}; starts a day there: mean {sum(b['starts'] for b in S) / max(len(S), 1):.1f}, most {max([b['starts'] for b in S] or [0])}")
print(f"today's own stop acts in {sum(a['idle'] > 0 for a, _ in P)}; peak over the top higher by more than 0.05 K: {sum(b['peak'] > a['peak'] + .05 for a, b in P)}, lower: {sum(b['peak'] < a['peak'] - .05 for a, b in P)};",
      f"hours under the minimum more: {sum(b['under'] > a['under'] for a, b in P)}; hot water missed more: {sum(b['missed'] > a['missed'] + .01 for a, b in P)}; heat pump starts more/fewer: {sum(b['hp'] > a['hp'] for a, b in P)}/{sum(b['hp'] < a['hp'] for a, b in P)}, sum {sum(b['hp'] - a['hp'] for a, b in P):+d}")
for q in sorted(T): print(f"  {q:40s} rows {len(rows[q]):4d}  better {T[q]['better']:4d}  same {T[q]['same']:4d}  worse {T[q]['worse']:4d}")
for x in worse: print("  WORSE", x)
