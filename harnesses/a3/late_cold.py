"""a3 variant of m3_tail late: no earlier step-0 cycle, so no dedupe hides step k-1 values on offset/valve/freq."""
import os, sys, asyncio, argparse
sys.path.insert(0, os.path.abspath("dev/audit/rounds/round12pre/D16/k2"))
import m3_tail as M
import plants as P
ap = argparse.ArgumentParser(); ap.add_argument("--perturb", action="store_true"); a = ap.parse_args()
if a.perturb: M.perturb()
async def go():
    hass, c = M.coord(); plan = M.build_plan(); log = []
    now = await M.cycle(c, plan, 14 + 40/60, 15 + 10/60)
    w, r = M.grade(plan, P._r11ar_settle(hass), now, log, "cycle")
    print("\n".join(log)); print(f"RESULT cold_late_wrong_step_writes={w} right={r}")
asyncio.run(go())
