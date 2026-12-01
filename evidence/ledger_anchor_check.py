import json, subprocess, sys, collections
sys.path.insert(0, "tests")
import mutation_table as mt
mb = subprocess.check_output(["git","merge-base","origin/main","HEAD"],text=True).strip()
files = subprocess.check_output(["git","diff","--name-only",f"{mb}...HEAD","--","tests/mutation_ledger/killed_by"],text=True).split()
inv = mt.inventory()
by = collections.defaultdict(list)
for s in inv: by[s["anchor"]].append(s)
specs = {}
for n in ["ledger_guard_pins","ledger_features_surface","ledger_features_plan"]:
    specs[n] = json.load(open(f"dev/audit/rounds/round11/D3/pins-fabric/{n}.json"))
drv = {"tests/guard_pins.py":"ledger_guard_pins","tests/features_surface.py":"ledger_features_surface","tests/features_plan.py":"ledger_features_plan"}
bad=0; tot=collections.Counter()
for f in files:
    r = json.load(open(f)); a = r["anchor"]; sites = by.get(a, [])
    tot[r["killed_by"]]+=1
    sp = specs.get(drv.get(r["killed_by"]), [])
    # match each site: spec entry with same file, whose old text contains the site's old line
    miss=[]
    for s in sites:
        ok = any(e["file"]==s["file"] and s["old"].strip() in e["old"] and e["old"].replace(s["old"],s["new"],1)==e["new"] and e["old"].count(s["old"])>=1 for e in sp)
        if not ok: miss.append((s["line"], s["kind"], s["old"].strip()[:60]))
    oldmatch = any(s["old"]==r.get("old") or s["old"].strip()==str(r.get("old","")).strip() for s in sites)
    if not sites or miss or not oldmatch:
        bad+=1; print("CHECK", a, r["killed_by"], "sites", len(sites), "miss", miss, "oldmatch", oldmatch)
print("rows", len(files), dict(tot), "flagged", bad)
