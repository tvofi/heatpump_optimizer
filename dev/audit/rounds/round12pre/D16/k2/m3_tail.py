"""D16 M3 (timing): the step-derived writers (ECL110 displace on MQTT + the heat-curve
offset entity, compressor frequency, mixing-valve target, space circulation pump) write
the value of the plan step covering the clock when the write reaches hass.services.async_call.

Metric (one line): wrong_step_writes = number of service calls, made while the clock is in
plan step k, whose value equals the harness plan's index k-1 entry and differs from its
index k entry (oracle: plain indexing of the harness-built result's displace_schedule,
valve_target_schedule, power_schedule + dhw_power_schedule through the stubbed freq map).

Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_tail.py [--scenario S] [--perturb]
Scenarios:
  boundary  cycle in step 0 (T0+1min), then the production minute tick (pump_arbiter.supply_tick)
            at T0+16min (step 1). Expected: RESULT boundary_wrong_step_writes=0.
  idle_entry as boundary with step 0 booked idle (0, 0) and step 1 space 1.5 kW (cell 3530's
            'partial entered from idle' for the tail writers). Expected 0 wrong, >=4 right.
  late      the solve's cut at T0+14:40 (step 0, coordinator._cut_action), the cycle's
            actuation (_actuate_plan: _apply_action + the step tail) at T0+15:10 (step 1),
            then minute ticks to T0+21:10. Expected unperturbed: late_wrong_step_writes>=1,
            late_freq_step1_lands_minute = 16.17 (first tick after the boundary).
            --perturb (in memory: _actuate_plan re-cuts when the stamped step is not the
            clock's step) -> late_wrong_step_writes=0.
  null_late same as late with cut and actuation in the same step (T0+14:20 / T0+14:50):
            expected 0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.  Machine: shared audit box.
Count key: the value carried by each call reaching hass.services.async_call (number set_value
'value', mqtt publish 'payload' / legacy JSON command.displace), keyed by entity/topic.
Instrumented symbols: coordinator.HeatPumpOptimizerCoordinator._async_step_tail,
_actuate_plan, _cut_action; pump_arbiter.supply_tick.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, asyncio, tempfile, argparse, functools
from datetime import timedelta
from dataclasses import replace
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
TMP = tempfile.mkdtemp(prefix="d16k2_")
os.environ.setdefault("HPO_PLANDATA", TMP)

import plants as P  # noqa: E402  (tests/plants.py: the r11ar plant on coord_all_features + every actuator)
from heatpump_optimizer import pump_arbiter as pa, boost  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_start  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

T0 = P._R11AR_T0
# Harness plan: step 0 and step 1 booked differently on every step-derived channel.
DISPLACE = [-1.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0]
VALVE = [20.0, 17.0, 17.0, 17.0, 17.0, 17.0, 17.0, 17.0]
DUTIES = "sbbbbbbb"   # step 0: space 1.5 kW; steps 1..: space 1.5 + hot water 2.0 kW


def freq_of(kw):
    return round(30.0 + 10.0 * kw)  # the stubbed frequency map: an input, linear in the commanded kW


def build_plan(duties=None):
    base = P._r11ar_plan(duties or DUTIES)
    return replace(base, displace_schedule=list(DISPLACE), heat_pump_on_schedule=[True] * len(DUTIES),
                   valve_target_schedule=list(VALVE))


def oracle(plan, k):
    """Plain indexing of the harness's own result: nothing from pump_arbiter."""
    kw = plan.power_schedule[k] + plan.dhw_power_schedule[k]
    return {"mqtt:ecl110/displace/set": str(int(round(plan.displace_schedule[k]))),
            "mqtt:ecl110/command": str(int(round(plan.displace_schedule[k]))),
            "number.offset": float(int(round(plan.displace_schedule[k]))),
            "number.freq": float(freq_of(kw)),
            "number.valve": float(plan.valve_target_schedule[k])}


def value_of(data):
    if "payload" in data:
        p = str(data["payload"])
        return str(json.loads(p)["command"]["displace"]) if p.startswith("{") else p
    v = data.get("value", data.get("temperature"))
    return None if v is None else float(v)


def coord():
    hass = P._r11ar_hass()
    cfg = P._r11ar_config()
    entry = P._r11ar_Entry(data=cfg, entry_id=f"d16k2_{next(P._R11AR_IDS)}") if hasattr(P, "_r11ar_Entry") else None
    if entry is None:
        from harness import FakeEntry
        entry = FakeEntry(data=cfg, entry_id=f"d16k2_{next(P._R11AR_IDS)}")
    c = P._r11ar_coord(hass, entry)
    c._mode = P._R11AR_AUTO if hasattr(P, "_R11AR_AUTO") else "auto"
    c._freq_map.recommend = lambda kw, *_a, **_k: float(freq_of(kw))
    return hass, c


def at(minutes):
    t = T0 + timedelta(minutes=minutes)
    dt_util.freeze(t)
    return t


def grade(plan, calls, now, log, label):
    """Count calls in step k carrying index k-1's value where k-1 and k differ."""
    k = int((now - plan.timestamps[0]).total_seconds() // 900)
    want, prev = oracle(plan, k), oracle(plan, k - 1) if k >= 1 else {}
    wrong = right = 0
    for _d, _s, data in calls:
        key = P._r11ar_key(data or {})
        if key not in want:
            continue
        got = value_of(data)
        if got == want[key]:
            right += 1
            log.append(f"{label} t={now.time()} step={k} {key}={got} OK")
        elif key in prev and got == prev[key] and prev[key] != want[key]:
            wrong += 1
            log.append(f"{label} t={now.time()} step={k} {key}={got} WRONG-STEP (want {want[key]}, step {k-1}'s)")
        else:
            log.append(f"{label} t={now.time()} step={k} {key}={got} other (want {want[key]})")
    return wrong, right


async def tick(c, minutes):
    now = at(minutes)
    held = pa.state_for(c)
    await pa.supply_tick(held, held.wiring, now)
    return now


async def cycle(c, plan, cut_min, act_min, opt=None):
    """The production cycle's write half: the solve's one cut, then _actuate_plan."""
    at(cut_min)
    c._optimization_result, c._last_optimization = plan, T0 + timedelta(minutes=cut_min)
    c._cut_action(opt or HeatPumpOptimizer(c._thermal_model, c._ctx._opt_config))
    now = at(act_min)
    await c._actuate_plan()
    return now


async def scenario_boundary(log, duties=None, prefix="boundary"):
    hass, c = coord()
    plan = build_plan(duties)
    await cycle(c, plan, 1, 1)
    P._r11ar_settle(hass)
    now = await tick(c, 16)
    w, r = grade(plan, P._r11ar_settle(hass), now, log, "tick")
    missing = [k for k, v in oracle(plan, 1).items() if not any(P._r11ar_key(d or {}) == k for _x, _y, d in calls)] if False else None
    return {f"{prefix}_wrong_step_writes": w, f"{prefix}_right_step_writes": r}


async def scenario_late(log, cut, act, prefix):
    hass, c = coord()
    plan = build_plan()
    # an earlier cycle in step 0 wrote step 0's values (so step 0's frequency is no longer "new")
    await cycle(c, plan, 1, 1)
    P._r11ar_settle(hass)
    c._freq_last_write = None
    wrong = right = 0
    now = await cycle(c, plan, cut, act)
    calls = P._r11ar_settle(hass)
    w, r = grade(plan, calls, now, log, "cycle")
    wrong += w; right += r
    k_now = int((now - plan.timestamps[0]).total_seconds() // 900)
    freq_land = round(act, 2) if k_now == 1 and any(
        P._r11ar_key(d or {}) == "number.freq" and value_of(d) == oracle(plan, 1)["number.freq"] for _x, _y, d in calls) else None
    m = act + 1.0
    while m <= act + 7.0:
        now = await tick(c, m)
        calls = P._r11ar_settle(hass)
        w, r = grade(plan, calls, now, log, "tick")
        wrong += w; right += r
        for _d, _s, data in calls:
            if P._r11ar_key(data or {}) == "number.freq" and value_of(data) == oracle(plan, 1)["number.freq"] and freq_land is None:
                freq_land = round(m, 2)
        m += 1.0
    return {f"{prefix}_wrong_step_writes": wrong, f"{prefix}_right_step_writes": right,
            f"{prefix}_freq_step1_lands_minute": freq_land if freq_land is not None else -1}


def perturb():
    """In-memory one-line production edit: the cycle re-cuts the action when its stamped step is not now's."""
    orig = Coord._actuate_plan

    async def _actuate_plan(self):
        if pa.state_for(self).step_cut != plan_step_start(dt_util.now()):
            self._cut_action()
        await orig(self)
    Coord._actuate_plan = _actuate_plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default="all", choices=["all", "boundary", "idle_entry", "late", "null_late"])
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args()
    if a.perturb:
        perturb()
    log, res = [], {}
    if a.scenario in ("all", "boundary"):
        res.update(asyncio.run(scenario_boundary(log)))
    if a.scenario in ("all", "idle_entry"):
        res.update(asyncio.run(scenario_boundary(log, "-sssssss", "idle_entry")))
    if a.scenario in ("all", "late"):
        res.update(asyncio.run(scenario_late(log, 14 + 40 / 60, 15 + 10 / 60, "late")))
    if a.scenario in ("all", "null_late"):
        res.update(asyncio.run(scenario_late(log, 14 + 20 / 60, 14 + 50 / 60, "null_late")))
    if a.v:
        print("\n".join(log))
    for k, v in res.items():
        print(f"RESULT {k}={v} count")
    import time
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT perturbed={int(a.perturb)} flag")


if __name__ == "__main__":
    main()
