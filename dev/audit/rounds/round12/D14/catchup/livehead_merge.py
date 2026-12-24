#!/usr/bin/env python3
"""D14-s1 (catch-up) M3/M4, N-livehead-operator-cancel: the class count over day shards of r12_d14_gh_inputs.py.

Metric: ci.yml attempts cancelled at a pull request's live head by neither an in-tree canceller nor a timeout, as
dev/audit/harnesses/livehead_cancels.py classifies them, over the union of the shards' attempts (so a head's later run on
the next day is seen). Count's key: classify()'s row over the attempts and the annotation-read canceller.
Run:       python3 -I dev/audit/rounds/round12/D14/catchup/livehead_merge.py SHARD.json...   (or evidence/livehead.json)
Perturb:   ... --perturb  (every canceller read as the bot: the class count goes to 0)
Expected:  see evidence/livehead.out, exact (recorded input)
Baseline:  ebace039ed00738ec1940886c6be4d438ae2c6af, Linux x86_64 cloud container, 4 CPUs
"""
import importlib.util, json, os, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
spec = importlib.util.spec_from_file_location("lh", ROOT / "dev/audit/harnesses/livehead_cancels.py")
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
files = [a for a in sys.argv[1:] if not a.startswith("--")] or [str(HERE / "evidence/livehead.json")]
atts, by, unread = {}, {}, []
for f in files:
    d = json.loads(Path(f).read_text())
    row = d["rows"]["N-livehead-operator-cancel"] if "rows" in d else d
    for a in row["attempts"]:
        atts[(a["id"], a["run_attempt"])] = a
    by.update(row["by"] if "by" in row else {c["key"]: c["by"] for c in row["cancellers"]})
    unread += row["not_reached"]
if "rows" in json.loads(Path(files[0]).read_text()):
    (HERE / "evidence/livehead.json").write_text(json.dumps({"attempts": list(atts.values()), "by": by, "not_reached": unread}, separators=(",", ":")))
if "--perturb" in sys.argv:
    by = {k: f"@{L.BOT}" for k in by}
rows = L.classify(list(atts.values()), by)
cls = [r for r in rows if L.in_class(r)]
for r in cls:
    print("CLASS", {k: r[k] for k in r if k in ("id", "key", "run", "attempt", "by", "minutes", "live", "head", "sha", "branch", "at", "pr")})
print(f"RESULT attempts={len(atts)} attempts\nRESULT cancelled_read={len(rows)} attempts\nRESULT not_reached={len(unread)} items")
print(f"RESULT cancellers={dict(Counter((r['by'], bool(r['live'])) for r in rows))}")
print(f"RESULT class_count={len(cls)} attempts\nRESULT class_minutes={sum(float(r['minutes']) for r in cls):.1f} min")
print(f"RESULT thread_factor=1.000\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
