"""D14-s1: N-future-clamp, N-reap-lock, N-event-misattribution, N-wrong-law, N-unbounded-retention through production.
Metrics: clamped = legitimately future stored instants the load bound rewrites; reap_slow = reaps not done within 2 s under a held
  solve lock; dip_booked = kWh booked as a draw by a charge-start dip; law_wrong = physical effects whose sign is not the law's;
  grown = containers whose length after 4 years of daily (or 3000 cyclic) folds exceeds the length after half that span.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/state_seams.py [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: all 0 (dip_booked < 0.05 kWh, draw_booked > 0.05); --perturb: every one up.
Hooked: store:_bound_instants, coordinator:_shutdown_process_pool, dhw_learning async_learn_dynamics, thermal_model:ThermalModel,
  cop_law, price_model:PriceShapeLearner, wear:StartCounter, tariff:PeakTracker. Perturbation (in memory): lead and ahead_h zeroed;
  the reap waits on the lock first; the charge flag is hidden from the learner; COP derate added; trims removed.
Machine: box B7. Counts only; the 2 s reap bound is a yes/no.
"""
import hdr, sys, asyncio, io, threading, types, inspect
from datetime import datetime, timedelta, timezone
from harness import FakeHass, FakeEntry
from homeassistant.util import dt as dt_util
from heatpump_optimizer import store as S, store_schema as SS, coordinator as cm, const as c, thermal_model as tm, cop_law, price_model as pm, wear, boost
from borrow import borrow
P = "--perturb" in sys.argv; now = dt_util.as_utc(dt_util.now()); H = lambda h: (now + timedelta(hours=h)).isoformat()
cl = 0
for store, lead, doc in (("boost", boost._MAX_LEAD, {k: {"until": H(c.BOOST_MAX_HOURS)} for k in ("dhw","space","block_dhw","block_space")}),
        ("boost", boost._MAX_LEAD, {"space_settle": {"until": H(c.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS)}}),
        ("ledger", timedelta(0), {"fuse_advisor_due": H(7*24)}), ("accuracy", timedelta(0), {"accuracy": {"lead_pending": [[H(24), 1.0, 1.0]]}, "dhw_accuracy": {"lead_pending": [[H(24), 1.0, 1.0]]}})):
    node = S.domain_tries().get(store, {}); hits = []
    if P: lead = timedelta(0) - timedelta(hours=200)
    out = S._bound_instants(doc, now + lead, store, timezone.utc, hits, (), node); cl += len(hits); print(f"SEAM future {store} {list(doc)} known={bool(node)} clamped={hits}")
ns = dict(_g511_io=io, _f15_threading=threading, _f15_cmod=cm); borrow(ns, "_F15WorkerHandle", "_f15_reap_under_solve")
if P:
    o = cm._shutdown_process_pool
    def locked(**k):
        with cm._PROCESS_LOCK: pass
        return o(**k)
    cm._shutdown_process_pool = locked
fast, killed, cleared = ns["_f15_reap_under_solve"](); slow = int(not fast); print(f"SEAM reap fast={fast} killed={killed} cleared={cleared}")
ns = dict(Coord=cm.HeatPumpOptimizerCoordinator, FakeHass=FakeHass, _r7d203_entry=FakeEntry, dt_util=dt_util, timedelta=timedelta, _aio=asyncio); borrow(ns, "_chg_seq")
dips = [(50.0,50.0,48.0,47.0,48.5,50.0,50.0), (55.0,55.0,53.5,52.0,53.0,55.0,55.0), (45.0,45.0,43.5,43.0,45.0,46.0,46.0)]; dip = 0.0
for d in dips: b = ns["_chg_seq"](d, charged=not P)[0]; dip += b; print("SEAM dip", d, "booked", b)
draw = ns["_chg_seq"]((50.0,50.0,48.0)+(47.0,)*7)[0]
if P: tm.derated_cop = cop_law.derated_cop = lambda cop, f: cop * (2 - f)
M = tm.ThermalModel; mk = lambda **k: M(tm.ThermalParameters(**k)); m = mk(); mc = mk(cop_flow_carnot=True); bad = 0; laws = 0
# compared above the documented resistive floor of 1.0, with the lift priced (cop_flow_carnot)
def law(n, ok):
    global bad, laws
    laws += 1; bad += not ok; print("SEAM law", n, "ok" if ok else "WRONG")
g = range(-20, 16, 5)
law("space COP does not fall as outdoor rises", all(m.compute_cop(t+5.0) >= m.compute_cop(float(t)) for t in g))
law("space COP falls with flow temperature", all(mc.compute_cop(float(t), flow_temp=55.0) < mc.compute_cop(float(t), flow_temp=35.0) for t in g if mc.compute_cop(float(t), flow_temp=45.0) > 1.0))
law("DHW COP falls with tank temperature", all(m.compute_cop_dhw(float(t), 60.0) < m.compute_cop_dhw(float(t), 45.0) for t in g if m.compute_cop_dhw(float(t), 45.0) > 1.0))
law("wind raises loss", m.effective_heat_loss_coefficient(.2, 10) > m.effective_heat_loss_coefficient(.2, 0))
law("rain raises loss monotonically", all(m.effective_heat_loss_coefficient(.2, 0, a/10) <= m.effective_heat_loss_coefficient(.2, 0, (a+1)/10) for a in range(40)))
law("sun warms, none at night", m.compute_solar_gain(500) > 0 == m.compute_solar_gain(0))
law("a derate lowers COP and keeps the resistive floor", all(1.0 <= cop_law.derated_cop(x, .8) <= x for x in (1.0, 2.0, 4.0)) and cop_law.derated_cop(4.0, .8) < 4.0)
law("Carnot falls with lift", cop_law.carnot_cop(35, 0) > cop_law.carnot_cop(55, 0) > 1)
pl = tm.ThermalParameters(); lo, hi = tm.partload_factor(pl, .1), tm.partload_factor(pl, pl.max_electrical_power); law("part-load derate never raises COP", hi <= lo <= 1.0 + 1e-9)
sz = {}
if P: pm._newest_days = lambda d: set(d)
def span(days):
    L = pm.PriceShapeLearner(); W = wear.StartCounter(); W.queued = None; t0 = datetime(2022,1,1,tzinfo=timezone.utc)
    if P: wear.KEEP_MONTHS = 10**6
    fn = next(f for n, f in inspect.getmembers(L, inspect.ismethod) if n in ("observe","learn","learn_days","fold","fold_days"))
    for i in range(days):
        t = t0 + timedelta(days=i); rows = [{"total": 1+.5*((h+i)%24)/24, "starts_at": (t+timedelta(hours=h)).isoformat()} for h in range(24)]
        try: fn(rows, t + timedelta(hours=23))
        except TypeError: fn(rows)
        W.fold(t, True); W.fold(t+timedelta(hours=1), False)
    return {"PriceShapeLearner.days_seen": len(L.days_seen), "StartCounter.months": len(W.months)}
a, b = span(730), span(1460); grown = 0
for k in a: g2 = b[k] > a[k]; grown += g2; print(f"SEAM retention {k} at 2y={a[k]} at 4y={b[k]} grown={int(g2)}")
print(f"RESULT clamped={cl} instants"); print(f"RESULT reap_slow={slow} reaps"); print(f"RESULT dip_booked={dip:.4f} kWh"); print(f"RESULT draw_booked={draw:.4f} kWh")
print(f"RESULT laws={laws} laws"); print(f"RESULT law_wrong={bad} laws"); print(f"RESULT grown={grown} containers"); hdr.tail()
