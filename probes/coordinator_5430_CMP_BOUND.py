"""Probe: coordinator.py:5430 CMP_BOUND in HeatPumpOptimizerCoordinator._fold_cop_evidence.

Mutant: `        if not np.isfinite(observed_cop) or observed_cop < 0.1:`
Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/coordinator_5430_CMP_BOUND.py
Instrumented: the real _fold_cop_evidence and _apply_cop_scale on a duck-typed coordinator whose
  config declares a thermal-power entity (probe_install -> measured heat, so cop_sample() is True),
  cop_scale 1.0, a real accuracy.MeasuredCop; _observe_cop_health / _fold_capacity_envelope are
  recorded, not run, and _publish_params is a recorder. Evidence: commanded 2.0 kW, heat 0.2 kW over 2.0 kW electric, an observed COP of exactly the double 0.1,
  modelled COP 3.0 (reference (3.0, False, None)). Folded 10 times (ten such intervals).
Metric keys: refusal = the first fold's return (COP_REFUSED_OBSERVED or None); cop_scale_after_10 =
  the learned COP correction every plan's cost runs through (published to the model's params);
  measured_cop_recorded = MeasuredCop.cop (the health watch's figure); health_calls = how many
  folds reached _observe_cop_health.
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer.accuracy import MeasuredCop  # noqa: E402

F = "custom_components/heatpump_optimizer/coordinator.py"
L = 5430
OLD = "        if not np.isfinite(observed_cop) or observed_cop <= 0.1:"
ARMS = {"orig": None, "mutant": "        if not np.isfinite(observed_cop) or observed_cop < 0.1:", "null": OLD + "  # probe-null"}

for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    C = mod.HeatPumpOptimizerCoordinator
    published = []
    mod._publish_params = lambda coord, **kw: published.append(kw)
    health = []
    fake = types.SimpleNamespace(
        _config={const.CONF_THERMAL_POWER_ENTITY: "sensor.heat", const.CONF_POWER_ENTITY: "sensor.power"},
        _cop_scale=1.0, _cop_samples=0, _measured_cop=MeasuredCop(),
    )
    fake._apply_cop_scale = types.MethodType(C._apply_cop_scale, fake)
    fake._observe_cop_health = lambda *a, **k: health.append(a)
    fake._fold_capacity_envelope = lambda *a, **k: None
    refusals = [C._fold_cop_evidence(fake, 2.0, 2.0, 0.2, (3.0, False, None)) for _ in range(10)]
    print(f"RESULT {arm}.refusal={refusals[0]!r}")
    print(f"RESULT {arm}.cop_scale_after_10={fake._cop_scale:.6f}")
    print(f"RESULT {arm}.measured_cop_recorded={fake._measured_cop.cop!r}")
    print(f"RESULT {arm}.health_calls={len(health)}")
