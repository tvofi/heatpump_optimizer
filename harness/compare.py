"""compare.py FOLDER: NOW against each version, per house and day, beside the null (v11.3.5 again, its prices moved by one part in a million)."""
import glob, json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R = {}
for f in glob.glob(sys.argv[1] + "/*.json"): r = json.load(open(f)); R[r["house"], r["day"], r["price"], r["tree"], r["seed"]] = r
F = (("net", "%+.2f"), ("kwh", "%+.1f"), ("tap_kh", "%+.2f"), ("under_kh", "%+.2f"), ("room_min", "%+.2f"), ("room_mean", "%+.2f"), ("store_max", "%+.1f"), ("starts", "%+d"))
print("| house, day, price | pair | " + " | ".join(k for k, _ in F) + " | net % | same plans |\n|" + "---|" * (len(F) + 4))
for key in sorted({k[:3] for k in R if len(sys.argv) < 3 or sys.argv[2] in ', '.join(k[:3])}):
    for name, a, b in (("null: v11.3.5 again", ("v1135", 1), ("v1135", 0)), ("NOW - v11.3.5", ("now", 0), ("v1135", 0)), ("NOW - v11.2.0", ("now", 0), ("v1120", 0))):
        x, y = R.get(key + a), R.get(key + b)
        if x and y: print("|", ", ".join(key), "|", name, "|", " | ".join(p % (x[k] - y[k]) for k, p in F), "| %+.1f |" % (100 * (x["net"] / y["net"] - 1)), "yes |" if x["plans"] == y["plans"] else "no |")
