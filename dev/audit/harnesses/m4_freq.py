"""D16 M4 (effect): the compressor-frequency writer (coordinator._command_frequency via the
production step tick pump_arbiter.supply_tick) commands a frequency whose measured draw equals
the plan's booked kW at step k.

Metric (one line): freq_power_bias_pct = mean over the plan's steps of
100*(P_meas_k - P_plan_k)/P_plan_k, where P_plan_k = power_schedule[k] + dhw_power_schedule[k]
(plain indexing of the harness-built result) and P_meas_k is the step-average electrical draw of
a pump model (P = A*Hz + B, an integrating speed loop with tau=60 s from the previous step's speed
to the Hz that reached hass.services.async_call for number.freq). Also freq_power_max_err_pct.

Command:  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_freq.py [--perturb] [--null]
Expected (unperturbed): freq_power_bias_pct ~ +6 (always >= 0; up to one frequency decile of
over-delivery), freq_power_max_err_pct ~ 14.  --perturb (in memory: FrequencyMap.recommend
interpolates linearly between evidenced bucket mids instead of returning the first mid whose
predicted kW reaches the target) -> bias ~ 0.  --null (targets placed exactly at the bucket mids'
predicted kW) -> bias ~ 0 unperturbed.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.  Machine: shared audit box.
Count key: the 'value' of each number.set_value call on number.freq reaching hass.services.async_call.
Instrumented symbols: coordinator.HeatPumpOptimizerCoordinator._command_frequency,
freq_control.FrequencyMap.recommend / observe (the map is taught through production observe),
pump_arbiter.supply_tick.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, tempfile, argparse, math, time
from datetime import timedelta
from dataclasses import replace
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
TMP = tempfile.mkdtemp(prefix="d16k2_")
os.environ.setdefault("HPO_PLANDATA", TMP)

import plants as P  # noqa: E402
from heatpump_optimizer import pump_arbiter as pa, freq_control  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

T0 = P._R11AR_T0
A, B = 0.04, 0.2           # pump model: kW = A*Hz + B over the entity's 20..90 Hz
HZ_MIN, HZ_MAX = 20.0, 90.0
TAU_S, STEP_S = 60.0, 900.0


def pump_kw(hz):
    return A * hz + B


def targets(null):
    if null:
        span = (HZ_MAX - HZ_MIN) / 10
        mids = [HZ_MIN + (d + 0.5) * span for d in range(1, 9)]
        return [round(pump_kw(m), 4) for m in mids]  # what each evidenced bucket predicts at its mid
    return [round(1.2 + 0.15 * i, 3) for i in range(16)]  # 1.20 .. 3.45 kW


def plan_for(kws):
    n = len(kws) + 1
    base = P._r11ar_plan("s" * n)
    pw = [kws[0]] + list(kws)  # step 0 = step 1's draw (the cycle), graded from step 1
    return replace(base, power_schedule=pw, dhw_power_schedule=[0.0] * n,
                   heat_pump_on_schedule=[True] * n, displace_schedule=[0.0] * n,
                   valve_target_schedule=[20.0] * n)


def perturb():
    def recommend(self, target_kw, hz_min, hz_max):
        if not math.isfinite(target_kw) or not freq_control.planned_draw_runs(target_kw):
            return None
        c = self._evidenced(hz_min, hz_max)
        if not c:
            return None
        if target_kw <= c[0][1]:
            return round(c[0][0], 1)
        for (m0, p0), (m1, p1) in zip(c, c[1:]):
            if p0 <= target_kw <= p1:
                return round(m0 + (target_kw - p0) * (m1 - m0) / (p1 - p0), 1)
        return round(float(hz_max), 1)
    freq_control.FrequencyMap.recommend = recommend


async def run(null):
    hass = P._r11ar_hass()
    from harness import FakeEntry
    entry = FakeEntry(data=P._r11ar_config(), entry_id=f"d16k2m4_{next(P._R11AR_IDS)}")
    c = P._r11ar_coord(hass, entry)
    c._mode = "auto"
    del c._learned.freq_map.recommend          # the real map, not plants' stub
    for _ in range(8):                  # teach it through production observe, the pump model's samples
        for hz in range(20, 91):
            c._learned.freq_map.observe(float(hz), pump_kw(hz), HZ_MIN, HZ_MAX)
    kws = targets(null)
    plan = plan_for(kws)
    dt_util.freeze(T0 + timedelta(seconds=30))
    c._optimization_result, c._last_optimization = plan, dt_util.now()
    c._cut_action(HeatPumpOptimizer(c._thermal_model, c._ctx._opt_config))
    await c._actuate_plan()
    P._r11ar_settle(hass)
    speed = float(hass.states.get("number.freq").state)
    errs, rows = [], []
    for k in range(1, len(plan.timestamps)):
        now = plan.timestamps[k] + timedelta(seconds=30)
        dt_util.freeze(now)
        c._last_optimization = now                       # a re-solve keeps the plan fresh
        held = pa.state_for(c)
        await pa.supply_tick(held, held.wiring, now)
        calls = P._r11ar_settle(hass)
        cmd = [d["value"] for _d, s, d in calls if (d or {}).get("entity_id") == "number.freq"]
        hz = float(cmd[-1]) if cmd else float(hass.states.get("number.freq").state)
        # integrating speed loop: exponential approach over the step; step-average draw
        avg_hz = hz + (speed - hz) * (TAU_S / STEP_S) * (1 - math.exp(-STEP_S / TAU_S))
        speed = hz
        p_meas = pump_kw(avg_hz)
        p_plan = plan.power_schedule[k] + plan.dhw_power_schedule[k]     # oracle: plain indexing
        errs.append(100.0 * (p_meas - p_plan) / p_plan)
        rows.append(f"step {k}: plan {p_plan:.3f} kW cmd {hz} Hz meas {p_meas:.3f} kW err {errs[-1]:+.1f}%")
    return errs, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--null", action="store_true")
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args()
    if a.perturb:
        perturb()
    errs, rows = asyncio.run(run(a.null))
    if a.v:
        print("\n".join(rows))
    steady = errs  # every graded step
    print(f"RESULT freq_power_bias_pct={sum(steady)/len(steady):+.2f} pct")
    print(f"RESULT freq_power_max_err_pct={max(abs(e) for e in steady):.2f} pct")
    print(f"RESULT freq_steps_over_plan={sum(e > 1.0 for e in steady)} count")
    print(f"RESULT freq_steps_graded={len(steady)} count")
    srt = sorted(steady, key=abs)
    print(f"RESULT freq_power_bias_loo_pct={sum(srt[:-1])/len(srt[:-1]):+.2f} pct")
    print(f"RESULT freq_power_range_pct={min(steady):+.2f}..{max(steady):+.2f} pct")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT perturbed={int(a.perturb)} null={int(a.null)} flag")


if __name__ == "__main__":
    main()
