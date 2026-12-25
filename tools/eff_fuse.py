"""eff_fuse.py: what-if solves the fuse watch asks for in 10 days of 30 min cycles. Rows: no verdict yet, or last month's verdict held; the ask works or fails.
Metric: calls of FuseQuestion.simulate. Command: cd <tree> && PYTHONPATH=tests/hastub:custom_components python3 <this file>"""
import asyncio
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import fuse_advisor as fa
T0 = datetime(2026, 2, 1, 0, 30, tzinfo=timezone.utc)
async def run(held, works):
    n = [0]; w = fa.FuseWatch()
    if held: w.verdict = {"candidate_kw": 11.0, "month": "2026-01"}; w.at = T0 - timedelta(days=3)
    async def sim(kw):
        n[0] += 1
        return {"overrides": {"power_cap_kw": kw}, "projected_peak_kw": 5.0, "power_cap_breach_c": 0.0} if works else {"error": "x"}
    async def stored(): return None
    for i in range(480):
        q = fa.FuseQuestion(now=T0 + timedelta(minutes=30 * i), amps=20.0, smaller=16.0, candidate_kw=11.0, stored=stored,
                            may_solve=lambda: True, baseline_kw=lambda: 0.5, simulate=sim, steady_key="k")
        await w.review(q, blocked=None)
    return n[0]
for held in (False, True):
    for works in (True, False): print(f"RESULT last_month_verdict_held={held} ask_works={works} solves={asyncio.run(run(held, works))} of 480 cycles")
