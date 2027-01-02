"""second_table.py SECOND.jsonl: error of the first day's and the second day's figure against the lived one"""
import json
import statistics as st
import sys

rows = [json.loads(x) for x in open(sys.argv[1])]
print("rows", len(rows), "largest repeat difference", max(abs(r["repeat"]) for r in rows))
for k in ("first", "second"):
    e = sorted(abs(r[k] - r["lived"]) / r["day"] * 100 for r in rows)
    say = lambda r: r["house"][0] + ":" + r["ask"] + " %+.2f/%+.2f" % (r[k], r["lived"])
    wrong = [r for r in rows if r[k] * r["lived"] < 0]
    print(k, "error % of the day: median {:.1f}, 9 of 10 {:.1f}, worst {:.1f}".format(st.median(e), e[int(.9 * len(e))], e[-1]))
    print("   truth moved 3 %, sign wrong:", [say(r) for r in wrong if abs(r["lived"]) >= 0.03 * r["day"]])
    print("   shown as 3 % or more, sign wrong:", [say(r) for r in wrong if abs(r[k]) >= 0.03 * r["day"]])
