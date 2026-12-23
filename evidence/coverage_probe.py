# reviewer's probe: _month_coverage of a CLOSED month whose eligible hours are below its settled hours, unmutated vs `and`->`or`
import sys,inspect; sys.path[:0]=["custom_components","tests/hastub"]
from datetime import datetime,timezone
from heatpump_optimizer import scenario_savings as s, ledger as l
def cov(ns, sc=5.0, st=10.0, el=5.0):
    m=datetime(2026,10,1,tzinfo=timezone.utc); L=l.MonthlyLedger()
    for k,v in ((s.SETTLED_HOURS_META,st),(s.SCENARIO_ELIGIBLE_HOURS_META,el),(s.SCENARIO_HOURS_META,sc)): L.observe_meta_mean(m,k,v)
    return ns["_month_coverage"](L,L.months["2026-10"],"2026-10",7,"2026-12")
src=inspect.getsource(s._month_coverage); ns=dict(vars(s))
print("head:  settled 10 h, eligible 5 h, scenario 5 h, closed month ->",cov(vars(s)))
exec("from __future__ import annotations\n"+src.replace("eligible_h > 0 and key","eligible_h > 0 or key"),ns)
print("mutant and->or: same ledger ->",cov(ns))
print("the PR's own case (settled 10, eligible 5, scenario 20): head",cov(vars(s),20.0),"mutant",cov(ns,20.0))
