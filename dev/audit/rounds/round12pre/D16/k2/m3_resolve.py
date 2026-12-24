"""D16 M3 (timing across a re-solve): a re-solve inside step k that changes step k's booked kW
gets step k's new compressor frequency to the pump inside step k.

Metric (one line): freq_stale_minutes = minutes of step 1 after the re-solve's cycle (ticks at
T0+19 .. T0+29 min, production pump_arbiter.supply_tick) during which number.freq's state differs
from freq_map(power_schedule[1] + dhw_power_schedule[1]) of the RE-SOLVED harness plan (plain
indexing; the freq map is a stubbed input linear in kW).
Sequence: cycle at T0+1 (plan A), production tick at T0+15.5 (step 1, writes A's step-1 Hz),
re-solve cycle at T0+<resolve> (plan B: step 1 books 2.5 + 2.0 kW instead of 1.5 + 2.0 kW;
coordinator._cut_action + _actuate_plan), then ticks each minute to T0+29.

Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_resolve.py [--perturb] [--null]
Expected unperturbed: freq_stale_minutes=11 (the cycle's frequency write is refused by the 5-min
rate limit and _actuate_plan drops _async_step_tail's 'pending' answer, so no tick retries it
inside the step).  --perturb (in memory, one line: _actuate_plan stores the tail's answer in
pump_arbiter state's step_pending) -> 2 (lands at T0+21, the first tick past the rate limit).
--null (re-solve at T0+21, outside the rate limit) -> 0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.  Machine: shared audit box.
Count key: number.freq state as set by the number.set_value calls reaching hass.services.async_call.
Instrumented symbols: coordinator.HeatPumpOptimizerCoordinator._actuate_plan, _async_step_tail,
_command_frequency; pump_arbiter.supply_tick.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, tempfile, argparse, time
from dataclasses import replace
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="d16k2_")
os.environ.setdefault("HPO_PLANDATA", TMP)

import m3_tail as M  # noqa: E402
import plants as P  # noqa: E402
from heatpump_optimizer import pump_arbiter as pa  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402


def perturb():
    async def _actuate_plan(self):
        self._overlay_boost()
        await self._apply_action()
        async with pa.state_for(self).tail_lock:
            pa.state_for(self).step_pending = await self._async_step_tail()  # the one-line edit
    Coord._actuate_plan = _actuate_plan


async def run(resolve_min):
    hass, c = M.coord()
    plan_a = M.build_plan("sbbbbbbb")
    await M.cycle(c, plan_a, 1, 1)
    P._r11ar_settle(hass)
    now = M.at(15.5)
    c._last_optimization = now
    held = pa.state_for(c)
    await pa.supply_tick(held, held.wiring, now)
    P._r11ar_settle(hass)
    pw = list(plan_a.power_schedule)
    pw[1] = 2.5
    plan_b = replace(plan_a, power_schedule=pw)
    await M.cycle(c, plan_b, resolve_min, resolve_min)
    P._r11ar_settle(hass)
    want = float(M.freq_of(plan_b.power_schedule[1] + plan_b.dhw_power_schedule[1]))
    stale, m = 0, float(int(resolve_min) + 1)
    first = -1
    while m < 30:
        now = M.at(m)
        c._last_optimization = now
        await pa.supply_tick(held, held.wiring, now)
        P._r11ar_settle(hass)
        if float(hass.states.get("number.freq").state) != want:
            stale += 1
        elif first < 0:
            first = m
        m += 1.0
    return stale, first, want


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--null", action="store_true")
    a = ap.parse_args()
    if a.perturb:
        perturb()
    stale, first, want = asyncio.run(run(21.0 if a.null else 18.0))
    print(f"RESULT freq_stale_minutes={stale} minutes")
    print(f"RESULT freq_lands_minute={first} minute")
    print(f"RESULT freq_oracle_hz={want} Hz")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT perturbed={int(a.perturb)} null={int(a.null)} flag")


if __name__ == "__main__":
    main()
