# inh_census.py <checkout>: census: every blocked bus verdict (merge_throughput._bus_verdicts, deduped per (pr, head)) whose subject
# attributes the red to main; prints the rule's count and each hit. Rule: subject matches INH (case-insensitive).
import re, sys
from pathlib import Path
co = Path(sys.argv[1]); sys.path.insert(0, str(co/"tools"/"audit")); sys.path.insert(0, str(co/"tools"/"audit"/"seat"))
import merge_throughput as mt, subprocess
rl = mt.roster_lib; ref = rl.reader_ref(str(co), None)
roster = rl.show_roster(str(co), ref); path = rl.roster_path(str(co), ref)
crit, cwhy = mt.critical_read(co, ref, roster)
ctx = mt.FlowCtx(repo=co, tree="origin/main", remote="origin", roster=roster, roster_unavailable="", roster_ref=ref, roster_path=path, prefix="", record_prefix="record/", critical=crit, critical_unavailable=cwhy)
INH = re.compile(r"inherit|main's |from main|main [0-9a-f]{7,} carries|carries itself|on main too|main is red|red on main", re.I)
subj = {}
for line in subprocess.run(["git","-C",str(co),"log","--format=%s","--all","--grep=Fix review: blocked"],capture_output=True,text=True).stdout.splitlines():
    m = re.search(r"#(\d+) Fix review: blocked ([0-9a-f]{40})", line)
    if m: subj.setdefault((int(m.group(1)), m.group(2)), line)
seen=set(); hits=[]; blocked=0
for v in mt._bus_verdicts(ctx):
    if v[2] != "blocked" or (v[0], v[4]) in seen: continue
    seen.add((v[0], v[4])); blocked += 1
    s = subj.get((v[0], v[4]), "")
    if INH.search(s): hits.append((v[1].date().isoformat(), v[0], v[4][:10], v[3], s.split(": ",3)[-1][:260]))
print(f"blocked (pr, head) pairs on the bus: {blocked}; attributed to main: {len(hits)}")
for h in hits: print(*h)
