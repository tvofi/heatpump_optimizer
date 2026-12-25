"""Per row and arm: ship and the arm, seed-paired, with the null spread (ship across seeds) beside.
usage: python3 summarise.py <tsv>...   J = objective + priced hot-water miss at its shipped price; Kh = kelvin-hours of miss"""
import csv, collections, statistics as st, sys
rows = collections.defaultdict(dict)
for f in sys.argv[1:]:
    for x in csv.DictReader((l for l in open(f) if not l.startswith("EXAMINED")), delimiter="\t"):
        if x["objective_value"] == "ERROR": print("ERROR", x["row"], x["arm"], x["seed"], x["predicted_cost(space+dhw)"]); continue
        rows[x["row"], x["arm"]][x["seed"]] = x
F = lambda x, k: float(x[k]) if x[k] not in ("-", "") else 0.0
O, C, S, K, W, N, M = "objective_value", "predicted_cost(space+dhw)", "saving(predicted_savings)", "dhw_short_Kh", "wall_s", "batch_rows", "room_margin_K"
print("arm\trow\tobj_ship\tobj_arm\tnull_spread\td_obj%\tcost_ship\tcost_arm\tsav_ship\tsav_arm\tmissKh_ship\tmissKh_arm\tmargin_ship\tmargin_arm\ttank_ship\ttank_arm\trows_ratio\thits")
for (row, arm), by in sorted(rows.items(), key=lambda i: (i[0][1], i[0][0])):
    ship = rows.get((row, "ship"), {})
    both = [s for s in by if s in ship]
    if arm == "ship" or not both: continue
    m = lambda d, k: st.mean(F(d[s], k) for s in both)
    vals = [F(x, O) for x in ship.values()]
    hits = max((by[s]["hits"] for s in both), key=len)
    print(arm, row, f"{m(ship,O):.3f}", f"{m(by,O):.3f}", f"{max(vals)-min(vals):.3f}", f"{100*(m(by,O)/m(ship,O)-1):+.2f}", f"{m(ship,C):.2f}", f"{m(by,C):.2f}",
          f"{m(ship,S):.2f}", f"{m(by,S):.2f}", f"{m(ship,K):.2f}", f"{m(by,K):.2f}", f"{m(ship,M):.2f}", f"{m(by,M):.2f}",
          "/".join(f"{m(ship,k):.1f}" for k in ("max_dhw_tank_C","max_buffer_C")), "/".join(f"{m(by,k):.1f}" for k in ("max_dhw_tank_C","max_buffer_C")),
          f"{m(by,N)/max(m(ship,N),1):.2f}", hits[:60], sep="\t")
