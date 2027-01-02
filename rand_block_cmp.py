"""rand_block_cmp.py <one.jsonl> ...: writes, minutes and views of a frequency for a duty the pump is not in, a blocked duty asked for by nobody."""
import collections, json, sys
KW = {"idle": (0, 0), "min-cold-tank": (1, 0), "partial": (2.5, 0), "full": (4, 0), "dhw-only": (0, 2), "both": (2.5, 2)}
for f in sys.argv[1:]:
    c, shown = collections.Counter(), []
    for l in open(f):
        r = json.loads(l); p = r["p"]; c["runs"] += 1; c["runs with a block in force"] += any(r["forced"])
        w = dict((m, v) for m, v in r["writes"]); c["writes"] += len(r["writes"])
        for m in range(p["minutes"]):
            a_s, a_d = (r["steps"][m][0] or 0) > 0, (r["steps"][m][1] or 0) > 0
            plan = KW[(p["before"] if m < p["at"] else p["after"])[m // 15]]
            if r["sup"][m] != "on" or r["mode"][m] not in ("DHW", "Heating"):
                continue
            c["shared step, action books one duty (min)"] += plan[0] > 0 and plan[1] > 0 and a_s != a_d
            if a_s == a_d or r["mode"][m] == ("Heating" if a_s else "DHW"):
                continue
            hz = 20 * ((r["steps"][m][0] or 0) + (r["steps"][m][1] or 0)); both = plan[0] > 0 and plan[1] > 0
            c["other duty than the action's (min)"] += 1; c["of them in a shared step (min)"] += both
            if m in w:
                c["writes in it"] += 1; c["writes in it, shared step"] += both; shown.append((p["seed"], m, w[m], r["mode"][m], r["steps"][m], r["forced"][m]))
            c["view shows the action's Hz in it (min)"] += bool(r["view"][m]) and abs(r["view"][m] - hz) < 1
    print(f.split("/")[-1], dict(c)); print("   ", shown[:8])
