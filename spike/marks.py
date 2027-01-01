"""An off-line pump, a fault, cooling or a stove that ended inside the interval (#5347's siblings): learner groups that still fold.
ARM --marks: _freeze_facts also answers a signal whose state last changed inside the sample, or stood at its opening. Drives the
finder's matrix on three house variants. NULL: the clean cycle's folds are the same with and without."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from datetime import timedelta
C = M.C; ENT = {"offline": "pump_offline", "fault": "pump_fault", "cooling": "pump_cooling"}
CH = {}
real_flag, real_put = M.Rig.flag, M.Rig.put
def flag(self, name, on, t): CH[name] = t; real_flag(self, name, on, t)
M.Rig.flag = flag
if "--marks" in sys.argv:
    real = C._freeze_facts
    def facts(co, since=None):
        f = real(co, since)
        if since is None: return f
        for n, why in ENT.items():
            if n in CH and CH[n] >= since and f.signals is None: f = M.replace(f, signals=why)
        if "external_heat" in CH and CH["external_heat"] >= since: f = M.replace(f, external_heat=True)
        return f
    C._freeze_facts = facts
for v in ("plain", "two_zone", "supply"):
    CH.clear(); clean, _ = M.one("none", "level", variant=v); out = [f"clean={len(clean)}"]
    for s in ("offline", "fault", "cooling", "external_heat"):
        for t in ("level", "mid"):
            CH.clear(); g, _ = M.one(s, t, variant=v); out.append(f"{s}/{t}={len(g & clean)}")
    print("MARKS", "with" if "--marks" in sys.argv else "without", v, *out)
