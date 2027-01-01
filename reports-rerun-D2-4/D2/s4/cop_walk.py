"""D2.M5 cross-covariate, COP arm: the COP scale under a small constant gain between the plan's ask and the metered draw.

Metric: |ln(cop_scale)| / |ln(1/gain)| after 60 days of 30 min cycles, true COP scale 1.0. A bounded learner answers
        a gain g with 1/g (amplification 1); amplification > 1.5 is a walk past what the reading says.
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/cop_walk.py
Expected: +-0.02 on the scale. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64.
Hooks: ThermalLearning._learn_cop, draw_range.fold, MeasuredCop.judge_ratio on the production coordinator.
Plants: heat  = the pump delivers the heat the plan priced, so its draw answers the learned scale (null control);
        power = the pump draws the electrical level the plan asked for (a commanded frequency, a duty-cycled on/off pump).
Loop: the ask is the house's need over the LEARNED COP, so the plan answers the scale each cycle.
Perturbation: --gain1 sets every gain to 1; every scale must return to 1.0.
"""
import _pin
from _pin import result, close
import asyncio, sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone
import numpy as np
G1 = "--gain1" in sys.argv; DAYS = 60
def arm(a):
    plant, gain, inst = a; g = 1.0 if G1 else gain
    import _coord
    from harness import learners_of
    from heatpump_optimizer import coordinator as cm, thermal_model as tm, draw_range as dr
    async def inline(hass, fn, *args): return fn(*args)
    cm._await_off_loop = inline
    cfg = {"indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out", "dhw_enabled": False, "heat_pump_power_entity": "sensor.meter"}
    if inst == "frequency": cfg.update({"compressor_freq_entity": "number.hz", "freq_control_mode": "control"})
    if inst == "on_off": cfg.update({"heat_pump_switch_entity": "switch.hp", "compressor_modulation": "on_off"})
    c = _coord.coord(**cfg); L = learners_of(c); p = c._thermal_params; truth = tm.ThermalModel(tm.ThermalParameters.from_config(cfg))
    rng = np.random.default_rng(5); t = datetime(2026, 1, 5, tzinfo=timezone.utc); ref = {}; path = []
    for i in range(DAYS * 48):
        out = 9.0 + 3.0 * np.sin(2 * np.pi * i / 48) + 2.0 * np.sin(2 * np.pi * i / 480)
        need = max(0.0, 0.30 * (21 - out)) * rng.uniform(.6, 1.6) + 2.0
        ask = float(np.clip(need / c._thermal_model.compute_cop(out), 0, p.max_electrical_power))
        draw = ask * g if plant == "power" else ask * c._thermal_model.compute_cop(out) / truth.compute_cop(out) * g
        c._pipeline.hub.run_action({"power": ask, "dhw_power": 0.0})
        t0 = t; t += timedelta(minutes=30); _coord.freeze(t)
        c._current_state = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=float(out))
        c._measured_power = draw
        dr.fold(c._accuracy.draw, draw, (ask, 0.0), p, frozen=False, distorted=False, defrost=False)
        L._learn_cop(c._accuracy.draw); r = L.measured_cop.refusal; ref[r] = ref.get(r, 0) + 1
        if i % 480 == 479: path.append(round(L.cop_scale, 3))
    _coord.freeze(None)
    return a, L.cop_scale, L.cop_samples, dr.ask_evidence(c._accuracy.draw), L.measured_cop.scale_response, ref, path
ARMS = [(pl, g, i) for pl, i in (("heat", "plain"), ("power", "plain"), ("power", "frequency"), ("power", "on_off")) for g in (.90, .95, .98, 1.05, 1.10)]
if __name__ == "__main__":
    amp = {}
    with ProcessPoolExecutor(3) as ex:
        for a, s, n, ev, resp, ref, path in ex.map(arm, ARMS):
            k = abs(np.log(s)) / abs(np.log(1 / a[1])); amp.setdefault((a[0], a[2]), []).append(k)
            print(f"  plant={a[0]} install={a[2]} gain={a[1]} cop_scale={s:.3f} (reading says {1/a[1]:.3f}) samples={n} evidence={ev} probe={resp} every10d={path} {ref}")
    for k, v in amp.items():
        v = sorted(v); result(f"{k[0]}.{k[1]}.amplification_mean_min_max_dropbest", f"{np.mean(v):.2f}/{v[0]:.2f}/{v[-1]:.2f}/{np.mean(v[:-1]):.2f}", "ratio")
    close()
