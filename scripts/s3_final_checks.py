"""s3_final_checks.py PIN_TREE S3_FINAL: claims of S3's summary that its data can settle: move readings under corrected counters, all games together, footprint-only blocks."""
import json, sys
sys.path.insert(0, sys.argv[1] + "/tools/audit"); from archscore import score
d = sys.argv[2] + "/data/"; a, b = (json.load(open(d + f)) for f in ("moves.json", "moves-three-counters.json")); mx = 0
for n, x, y in a["pairs"]:
    p, q = score.delta(a["vectors"][x], a["vectors"][y]), score.delta(b["vectors"][x], b["vectors"][y]); mx = max(mx, abs(p["dS"] - q["dS"]))
    if p["verdict"] != q["verdict"] or abs(p["dS"] - q["dS"]) > .0002: print("  differs", n, p["dS"], p["verdict"], "->", q["dS"], q["verdict"])
    if n.startswith("#"): print("  ", n, p["verdict"], "rises", p.get("rises"))
print("largest change of a move's dS under corrected counters", round(mx, 5), "over", len(a["pairs"]))
for f in ("games.json", "games-three-counters.json"): g = json.load(open(d + f)); print(f, "all_pay", g.get("all_pay", {}).get("dS"), {k: v["verdict"] for k, v in g.items() if v.get("kind") == "PAY"})
