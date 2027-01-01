"""Executed checks for the sampled ledger rows that rest on code outside their own excerpt. Run from the tree's root."""
import sys,re,ast,inspect
sys.path[:0]=["tools/audit/seat","tools/policy","tools/pr","tests","custom_components","tests/hastub"]
from pathlib import Path
rd=lambda p:Path(p).read_text()
import owed_watch as ow, ci_probe, bare_array, ci_priority
print("7 stamp", {s:bool(ow.FIRED_STAMP.match(s)) for s in ("2026-01-01T10:00Z","FIRED 2026-01-01T10:00","- FIRED 2026-01-01T10:00:01Z","- 2026-01-01T10:00Z")})
for f in ("sweep_gantt.py","verdict_audit.py"): print("7",f,re.findall(r".*(?:fire_stamp|FIRED_STAMP).*",rd("tools/audit/seat/"+f))[:4])
print("7 other parses",[p.name for p in Path("tools/audit/seat").glob("*.py") if re.search(r"FIRED_STAMP\.(match|search)",p.read_text())])
print("11",re.findall(r".*import merge_train.*",rd("tools/audit/seat/proof_watch.py"))[:3])
print("20",[l.strip()[:150] for l in rd("tools/audit/seat/bus.sh").split("\n") if "ledger.py" in l and "landed" in l][:4])
print("24 MIN_REMAINING",ci_probe.MIN_REMAINING); print("27 BEFORE",type(bare_array.BEFORE), "" in bare_array.BEFORE)
t=rd("tools/audit/seat/orchestrator_tick.py"); print("21",re.findall(r"^[A-Z_]*SECTIONS.*=.*",t,re.M)[:3]); m=re.search(r"todo = .*",t); print("21",m and m.group(0)[:200])
print('21 order',re.findall(r'^.*order = .*$|^SECTION.*$|^ORDER.*$',t,re.M)[:4])
mt=rd("tools/audit/seat/merge_train.py"); i=mt.find("def owed_reds"); print("28",[l.strip()[:140] for l in mt.split("\n") if "judged(" in l or "owed-reds" in l][:14])
print("15",[l for l,x in enumerate(mt.split("\n"),1) if "policy_fixture_builders()" in x]); print("17", "gate" in rd("tools/audit/seat/body_patch.sh"))
import heatpump_optimizer as h
for p in Path("custom_components/heatpump_optimizer").glob("*.py"):
    s=p.read_text(errors="replace")
    if "class BoostState" in s:
        c=next(x for x in ast.parse(s).body if isinstance(x,ast.ClassDef) and x.name=="BoostState"); print("19",p.name,ast.unparse(next(f for f in c.body if getattr(f,"name","")=="settle")))
try: ci_priority.check_setting(3)
except Exception as e: print("2",type(e).__name__,e)
print("5",[l.strip()[:140] for l in rd("tools/audit/seat/pr_cap.py").split("\n") if "dispatch" in l.lower() and "open" in l.lower()][:4])
print("5 uses of OVER in open_pr.sh",[l.strip()[:120] for l in rd("tools/audit/seat/open_pr.sh").split("\n") if re.search(r"\$OVER\b|\$\{OVER",l)])
