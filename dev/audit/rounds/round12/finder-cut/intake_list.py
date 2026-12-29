import json, re, sys
iss = json.load(open(sys.argv[1]))
rows, rollups, bad = [], [], []
for i in iss:
    b, t, n = i["body"] or "", i["title"], i["number"]
    sev = next((l["name"][4:] for l in i["labels"] if l["name"].startswith("sev:")), "")
    m = re.match(r"\[(D\d+|DX0)\]", t)
    if not m:
        mem = re.findall(r"^\| #(\d+) \|", b, re.M)
        rollups.append({"issue": n, "class": t.split("]")[0].strip("["), "members": [int(x) for x in mem]})
        continue
    dim = m.group(1)
    h = re.search(r"^## Harness\n(.*?)(?=^## )", b, re.S | re.M)
    cmds, srcs = [], []
    if h:
        for blk in re.findall(r"```\n(.*?)```", h.group(1), re.S): cmds.append(blk.strip())
        for line in h.group(1).splitlines():
            for c in re.findall(r"`([^`]+)`", line):
                if c.startswith("refs/") or c.startswith("harness/") and " " not in c: srcs.append(c); continue
                if re.search(r"python3|node|bash|pytest|\.sh\b|\.py\b|\.mjs\b", c) and " " in c: cmds.append(c)
            srcs += re.findall(r"refs/heads/[\w./-]+", line)
    ids = re.search(r"^## Finding ids\n(.*?)(?:\n\n|\Z)", b, re.S | re.M)
    rows.append({"issue": n, "dimension": dim, "severity": sev, "finding_ids": ids.group(1).strip().split(", ") if ids else [],
                 "harness": cmds, "harness_source": sorted(set(s for s in srcs if s.startswith("refs/"))), "title": t})
    if not cmds: bad.append(n)
json.dump({"findings": rows, "rollups": rollups}, open(sys.argv[2], "w"), indent=1)
from collections import Counter
print("findings", len(rows), "rollups", len(rollups), "no-harness-cmd", len(bad), bad[:20])
print(sorted(Counter(r["dimension"] for r in rows).items(), key=lambda x: int(x[0][1:]) if x[0][1:].isdigit() else 99))
print("severity", Counter(r["severity"] for r in rows))
