"""V2 independent harness, D16-k2-7.
Two metrics (one line each):
  wrong_calls = service calls made at a clock in step 1 to the ECL110 topics / offset entity carrying
                the plan's index-0 displace (index 0 != index 1), plain indexing of displace_schedule.
  dev_wrong_s = seconds of [15:00, 17:00) during which the device's displace (mqtt set-topic state)
                != index 1 of the plan, sampled every 5 s.
Sequence: cycle at T0+1 writes step 0; the next cycle's solve cut at C (step 0) and its actuation
(_actuate_plan) at A (step 1); production supply_tick at T0 + phi + n*60 s, interleaved in time
order (ticks between C and A run, as Home Assistant runs them while the cycle awaits). Swept over
(C, A) and phi. --fix: _actuate_plan re-cuts when the stamped step is not the clock's step.
--nocycle: the second cycle never actuates (ticks alone), the counterfactual for dev_wrong_s.
"""
import argparse, asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrig as V  # noqa: E402
import plants as P  # noqa: E402
from heatpump_optimizer import pump_arbiter as pa  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_start  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

DKEYS = ("mqtt:ecl110/displace/set", "mqtt:ecl110/command", "number.offset")


def val(data):
    if "payload" in data:
        p = str(data["payload"])
        return float(json.loads(p)["command"]["displace"]) if p.startswith("{") else float(p)
    return float(data.get("value"))


async def run(C, A, phi, nocycle):
    r = V.Rig()
    plan = V.make_plan()
    await r.cycle(plan, 1, 1)
    d0, d1 = plan.displace_schedule[0], plan.displace_schedule[1]
    ev = [(C, 0, "cut")] + ([] if nocycle else [(A, 1, "act")])
    ev += [(14.0 + phi / 60 + n, 2, "tick") for n in range(0, 4)]
    ev.sort()
    wrong_calls, dev_wrong_s, t, ei = 0, 0, 14.0, 0
    while t < 17.0 - 1e-9:
        while ei < len(ev) and ev[ei][0] <= t + 1e-9:
            m, _o, kind = ev[ei]; ei += 1
            r.at(m)
            if kind == "cut":
                r.c._optimization_result, r.c._last_optimization = plan, V.clock(m)
                r.c._cut_action(HeatPumpOptimizer(r.c._thermal_model, r.c._ctx._opt_config))
                continue
            if kind == "act":
                await r.c._actuate_plan(); calls = r.settle()
            else:
                calls = await r.tick(m)
            if V.step_of(m) == 1:
                for _d, _s, data in calls:
                    if P._r11ar_key(data or {}) in DKEYS and val(data) == d0 != d1:
                        wrong_calls += 1
        if t >= 15.0 and r.state("mqtt:ecl110/displace/set") != d1:
            dev_wrong_s += 5
        t += 5 / 60
    return wrong_calls, dev_wrong_s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--nocycle", action="store_true")
    a = ap.parse_args()
    if a.fix:
        orig = Coord._actuate_plan

        async def act(self):
            if pa.state_for(self).step_cut != plan_step_start(dt_util.now()):
                self._cut_action()
            await orig(self)
        Coord._actuate_plan = act
    tot_calls = 0
    for C, A in ((14 + 40 / 60, 15 + 10 / 60), (14 + 55 / 60, 15 + 5 / 60), (14.5, 15.75), (14 + 20 / 60, 14 + 50 / 60)):
        row = []
        for phi in (0, 15, 30, 45):
            w, s = asyncio.run(run(C, A, phi, a.nocycle))
            tot_calls += w
            row.append(f"phi={phi}s:calls={w},dev_wrong_s={s}")
        print(f"RESULT C={C:.3f} A={A:.3f} " + " ".join(row))
    print(f"RESULT total_wrong_calls={tot_calls} load1={os.getloadavg()[0]:.2f} fix={int(a.fix)} nocycle={int(a.nocycle)}")


if __name__ == "__main__":
    main()
