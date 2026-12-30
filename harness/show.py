"""show.py FOLDER: one row per finished life."""
import glob, json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R = [json.load(open(f)) for f in glob.glob(sys.argv[1] + "/*.json")]
print("tree house day price seed | net bill left kWh | tap K.h kWh/need | room | store max/limit low | starts cut diverted | under over | cpu write status")
for r in sorted(R, key=lambda r: (r["house"], r["day"], r["price"], r["tree"], r["seed"])):
    print(r["tree"], r["house"], r["day"], r["price"], r["seed"], "|", r["net"], r["bill"], r["left"], r["kwh"], "|", r["tap_kh"], r["tap_kwh"], r["need"], "|", r["room_min"], r["room_max"], r["room_mean"], "|", r["store_max"], r["limit"], r["low"], "|",
          r["starts"], r["cut"], r["diverted"], "|", r["under_kh"], r["over_kh"], "|", r["cpu"], r["write"], r["plans"], r["status"])
