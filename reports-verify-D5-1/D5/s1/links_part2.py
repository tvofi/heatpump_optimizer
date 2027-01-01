#!/usr/bin/env python3
"""D5.M2, part 2: request once more each external link part 1 could not reach.
Run from the export root: python3 dev/audit/rounds/round13/D5/s1/links_part2.py
Reads REPORT.json's or links_part2.json's rows; prints one row per link and RESULT lines."""
import concurrent.futures as cf, json, pathlib, re, subprocess
H = pathlib.Path(__file__).resolve().parent
src = H / "links_part2.json"
rows = json.load(open(src))["rows"] if src.exists() else [
    {"item": i} for c in json.load(open(H / "REPORT.json"))["coverage"] if c["step"] == "D5.M2" for i in c["not_reached"]]
def get(u):
    p = subprocess.run(["curl", "-sSL", "--max-time", "30", "-o", "/dev/null", "-w", "%{http_code} connect=%{http_connect}", u],
                       capture_output=True, text=True)
    return {"rc": p.returncode, "http": p.stdout.strip(), "err": p.stderr.strip()[:160]}
url = lambda r: re.search(r"https?://\S+", r["item"]).group(0)
urls = sorted({url(r) for r in rows})
with cf.ThreadPoolExecutor(6) as ex:
    got = dict(zip(urls, ex.map(get, urls)))
for r in rows:
    r.update(got[url(r)]); print(r["item"].split(" -- ")[0], r["rc"], r["http"], r["err"])
json.dump({"rows": rows}, open(src, "w"), indent=1)
ok = sum(r["rc"] == 0 and r["http"][:1] == "2" for r in rows)
print("RESULT links_retried", len(rows)); print("RESULT links_answered", ok)
