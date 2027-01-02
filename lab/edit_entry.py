import json, sys, datetime as dt
p, days, what = sys.argv[1], int(sys.argv[2]), sys.argv[3]; d = json.load(open(p))
for e in d["data"]["entries"]:
    if e["domain"] in ("heatpump_optimizer",):
        e["created_at"] = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).isoformat()
        for part in ("data", "options"):
            if what in ("drop",): e[part].pop("card_page", None)
        if what in ("tick",): e["options"]["card_page"] = True
json.dump(d, open(p, "w"))
