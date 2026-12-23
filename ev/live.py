"""Reviewer's: the driver's readers against live GitHub, reads only."""
import importlib.util,sys,json,subprocess
from pathlib import Path
T=Path(sys.argv[1]);s=importlib.util.spec_from_file_location("a",T/"tools/audit/seat/agy_cloud_admin_merge.py");a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
R="tvofi/heatpump_optimizer";H="a"*40
for cid in("7995383668","7761231887","99999999999"):
  for p in("CLAUDE.md","docs/x.md"):
    rv=[{"id":1,"user":{"login":"tvofi","id":70032254,"type":"User"},"state":"APPROVED","commit_id":H,"submitted_at":"2026-12-23T20:00:00Z","body":f"Approved by a seat under mandate {cid}."}]
    print(cid,p,a.owner_approval(R,rv,H,[p],a.default_run))
for pr in sys.argv[2:]:
    h=json.loads(subprocess.run(["gh","api",f"repos/{R}/pulls/{pr}"],capture_output=True,text=True).stdout)["head"]["sha"]
    try:print(pr,h[:10],a.check_reviews(R,int(pr),h,T))
    except SystemExit as e:print(pr,h[:10],e)
