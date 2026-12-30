"""table.py FOLDER: per house and day, the three versions beside each other (prices as given)."""
import glob, json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R = {}
for f in glob.glob(sys.argv[1] + "/*_0.json"): r = json.load(open(f)); R[r["house"], r["day"], r["price"], r["tree"]] = r
print("| house | mean out | prices | version | cost with end heat | tap K.h under 45 | coldest room | warmest room | mean room | K.h under 20 | warmest store / its maximum | kWh | starts |\n|" + "---|" * 13)
for h in ("field", "one", "one+direct", "two", "two+direct", "no-combi"):
    for d in ("-10", "7"):
        for p in ("typical", "moderate"):
            for t, n in (("v1120", "v11.2.0"), ("v1135", "v11.3.5"), ("now", "NOW")):
                r = R.get((h, d, p, t))
                print("|", h, "|", d, "|", p, "|", n, "|", "%.1f | %.2f | %.1f | %.1f | %.1f | %.1f | %.1f / %.0f | %.1f | %d |" % (r["net"], r["tap_kh"], r["room_min"], r["room_max"], r["room_mean"], r["under_kh"], r["store_max"], r["limit"], r["kwh"], r["starts"]) if r else "missing |")
