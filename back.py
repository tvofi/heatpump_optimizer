"""One reading dated back into last month. Run from a tree's root."""
import sys; sys.path[:0]=["custom_components","tests/hastub"]
from datetime import datetime,timezone
from heatpump_optimizer import tariff as T, ledger as L
t=lambda *a:datetime(*a,tzinfo=timezone.utc)
def run(seq,k):
    tar=T.CapacityTariff(enabled=True,price_per_kw=50.,peaks_averaged=k); tr=T.PeakTracker(); led=L.MonthlyLedger(); seen=[]
    for w,kw in seq:
        if hasattr(tr,"close_ended"): tr.close_ended(tar,w)
        for m,p in tr.billing_statements(tar): led.book_capacity(m,p,50.)
        tr.observe(w,kw,tar); seen.append(led.line("2026-10","capacity")["sek"])
    return seen
octo=[(t(2026,10,d,h),v) for d,v in ((20,6.),(24,5.),(28,4.)) for h in (9,10)]
for back in ((10,31),(10,26),(10,12)):
  for k in (1,3):
    nov=[(t(2026,11,1,h),2.) for h in (1,2,3)]
    s=run(octo+nov+[(t(2026,*back,4),1.)]+[(t(2026,11,1,h),2.) for h in (5,6,7)],k)
    print(f"stray dated {back[1]} Oct, {k} peak(s): October's fee before {s[8]:.0f}, after {s[-1]:.0f}")
def receipt(first_settled):
    """October's printed fee when the reading dated 12 Oct comes after, or before, November's first settlement."""
    tar=T.CapacityTariff(enabled=True,price_per_kw=50.,peaks_averaged=1); tr=T.PeakTracker(); led=L.MonthlyLedger(); rep={}
    def settle(w):
        global_rep=rep
        if hasattr(tr,"close_ended"): tr.close_ended(tar,w)
        for m,p in tr.billing_statements(tar): led.book_capacity(m,p,50.)
        global_rep.update(L.roll_receipts(led,rep,L.month_key(w),lambda m:{"fee":led.line(m,"capacity")["sek"]})[0])
    for w,kw in octo: tr.observe(w,kw,tar); settle(w)
    tr.observe(t(2026,11,1,0),2.,tar)
    if first_settled: settle(t(2026,11,1,0,15))
    tr.observe(t(2026,10,12,4),1.,tar)
    for h in (1,2,3): tr.observe(t(2026,11,1,h),2.,tar); settle(t(2026,11,1,h))
    return rep["2026-10"]["fee"]
print("October's receipt, stray after the first settlement of November:",receipt(True),"| before it:",receipt(False))
